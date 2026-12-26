"""仅管理解压目录对应的 DSH 链接和本机工作台。"""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import urllib.request
import http.client
import webbrowser
from relay import ROOT
from relay.runner import cli,FLAGS,status
from relay.store import URL,BASE,digest,atomic

NAME='memflow-wechat'
DSH=Path(os.getenv('DSH_HOME') or Path.home()/'.dsh')
PROFILE=DSH/'profiles'/'desktop'/'package.json'
HTTP=urllib.request.build_opener(urllib.request.ProxyHandler({}),urllib.request.HTTPHandler())


def request(route,token=None):
    req=urllib.request.Request(URL+'/api/'+route,headers={'Origin':URL})
    if token:
        req.add_header('X-Memflow',token)
        req.data=b'{}'
    with HTTP.open(req,timeout=4) as result:
        return json.load(result)


def running():
    try:
        info=request('health')
    except urllib.error.HTTPError as exc:
        raise ValueError('工作台端口已被其他服务使用，请关闭占用端口的程序') from exc
    except urllib.error.URLError:
        return False
    if info.get('app')!=NAME or info.get('instance')!=digest(str(BASE),str(ROOT)):
        raise ValueError('此端口已有另一个服务或另一份接力。请从原目录退出工作台再操作')
    return True


def stop():
    if running():
        try:
            request('stop',request('state')['token'])
        except urllib.error.HTTPError as exc:
            raise ValueError('工作台有任务正在执行，请稍后退出') from exc
        for _ in range(40):
            time.sleep(.15)
            try:
                if not running():
                    return
            except (ConnectionResetError,http.client.RemoteDisconnected):
                # Windows may reset the last health probe while closing its listener.
                continue
        raise ValueError('工作台正在退出，请稍后重试')


def open_app():
    if not running():
        p=subprocess.Popen([sys.executable,'-B','-X','utf8','-m','relay.service'],cwd=ROOT,
                           stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,
                           creationflags=FLAGS)
        for _ in range(70):
            time.sleep(.16)
            if running():
                break
            if p.poll() is not None:
                raise ValueError('工作台启动失败。请检查端口、本机项目目录权限和可用空间')
        else:
            raise ValueError('启动较慢，请稍后再打开')
    print('本机工作台',URL)
    webbrowser.open(URL)


def installed():
    if not PROFILE.exists():
        raise ValueError('请先启动一次 DeepSeek Harness 桌面版，完全退出后再安装')
    config=json.loads(PROFILE.read_text(encoding='utf-8-sig'))
    dep=config.get('dependencies',{}).get(NAME)
    if dep:
        path=dep.removeprefix('link:')
        if not dep.startswith('link:') or (PROFILE.parent/path).resolve()!=ROOT:
            raise ValueError('桌面版已有同名插件。请从原安装目录卸载后再换目录')
    elif NAME in config.get('dsh',{}).get('profile',{}).get('bundles',[]):
        raise ValueError('请先在 DSH 插件管理中核对已有的同名注册')
    return bool(dep)


def preserve_registrations(before):
    # DSH 管理器会重新发现包。即使某个旧包暂时无法发现，保留用户原有的注册顺序。
    after=json.loads(PROFILE.read_text(encoding='utf-8-sig'))
    prior=before.get('dsh',{}).get('profile',{}).get('bundles',[])
    current=after.get('dsh',{}).get('profile',{}).get('bundles',[])
    if not isinstance(prior,list) or not isinstance(current,list):
        raise ValueError('桌面配置结构已变化，请按 DSH 版本核对插件管理')
    keep=[k for k in prior if k!=NAME or k in current]
    merged=keep+[k for k in current if k not in keep]
    if merged!=current:
        after.setdefault('dsh',{}).setdefault('profile',{})['bundles']=merged
        atomic(PROFILE,json.dumps(after,indent=2,ensure_ascii=False)+'\n')
    return NAME in merged


def install(remove=False):
    exe=cli()
    if not exe:
        raise ValueError('请安装 DeepSeek Harness Windows 桌面版，或用 MF_WECHAT_DSH 指定 dsh.cmd 完整路径')
    print('DSH 命令行',exe)
    print('桌面插件配置',PROFILE)
    print('插件链接目录',ROOT)
    if any(ch in str(ROOT)+exe for ch in '&|<>^%!'):
        raise ValueError('请改用仅含中英文、数字、空格、短横线或下划线的目录')
    present=installed()
    if remove:
        stop()
        if not present:
            print('已卸载。项目数据保留。')
            return
    if present and not remove:
        stop()
    cmd=[exe,'plugin','--profile','desktop']+(['remove',NAME] if remove else ['add','link:'+ROOT.as_posix()])
    before=json.loads(PROFILE.read_text(encoding='utf-8-sig'))
    try:
        p=subprocess.run(cmd,creationflags=FLAGS,capture_output=True,timeout=120,cwd=ROOT)
    finally:
        registered=preserve_registrations(before)
    if p.returncode or registered==remove or installed()==remove:
        print((p.stderr or p.stdout).decode('utf-8','replace')[-450:])
        raise ValueError('DSH 插件操作失败。请完全退出 DSH，包括托盘进程，再检查安装目录、版本和网络')
    if remove:
        print('已移除微信插件链接，本机项目数据保留。')
    else:
        atomic(BASE/'python-path.txt',sys.executable)
        print('注册成功。请保留此目录，重新启动 DSH。双击“打开接力.cmd”即可使用工作台。')


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('action',choices=['install','open','stop','uninstall','check'])
    action=parser.parse_args().action
    if sys.version_info<(3,11):
        raise ValueError('请安装 Python 3.11 或更高版本，或使用 DSH 内置 Python')
    print('接力 · 微信项目 1.0.0   |   Python',sys.version.split()[0])
    print('本机数据目录',BASE)
    print('模型分析', '已检测到配置' if status()['ready'] else '可稍后按《先读我》配置。当前可离线导入和查看示例')
    if action=='install':
        install()
    if action=='uninstall':
        install(True)
    if action=='open':
        open_app()
    if action=='stop':
        stop()
        print('工作台已退出，本机项目保留。')
    if action=='check':
        print('桌面版注册',installed())
        print('工作台运行',running())


if __name__=='__main__':
    try:
        main()
    except (ValueError,OSError,subprocess.SubprocessError) as exc:
        print('操作未完成。',exc)
        print('安装来源 https://github.com/deepseek-ai/deepseek-harness')
        print('请参阅解压目录下的《先读我》和 docs 下的《常见问题》。')
        sys.exit(1)
