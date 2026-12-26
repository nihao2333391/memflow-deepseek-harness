"""桌面插件用 DSH 自带 CLI。分析进程使用独立、临时的配置目录。"""
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from urllib.parse import urlsplit
from relay import ROOT
from relay.store import dump,check

FLAGS=getattr(subprocess,'CREATE_NO_WINDOW',0)


def cli():
    choices=[os.getenv('MF_WECHAT_DSH'),Path(os.getenv('LOCALAPPDATA',''))/'Programs/DeepSeek Harness/resources/runtime/cli/bin/dsh.cmd',
             Path(os.getenv('ProgramFiles',''))/'DeepSeek Harness/resources/runtime/cli/bin/dsh.cmd',shutil.which('dsh')]
    return next((str(Path(x).resolve()) for x in choices if x and Path(x).is_file()),'')


def status():
    base=os.getenv('DEEPSEEK_BASE_URL') or 'https://api.deepseek.com/anthropic'
    result=dict(cli=bool(cli()),endpoint='需检查地址',ready=False)
    try:
        u=urlsplit(base)
        if u.hostname and (u.port is None or 0<u.port<=65535) and (u.scheme=='https' or u.scheme=='http' and u.hostname in ('127.0.0.1','localhost','::1')) and not (u.username or u.password or u.query or u.fragment):
            result['endpoint']=u.scheme+'://'+u.netloc
        else:
            return result
    except ValueError:
        return result
    result['ready']=bool(result['cli'] and os.getenv('DEEPSEEK_API_KEY','').strip())
    return result


def validate(obj,schema):
    kind=schema.get('type')
    if type(obj)!=dict(object=dict,array=list,string=str,boolean=bool,integer=int,number=float).get(kind) or ('enum' in schema and obj not in schema['enum']):
        raise ValueError('模型返回类型或选项错误')
    if kind=='object':
        if set(schema['required'])-obj.keys() or obj.keys()-schema['properties'].keys():
            raise ValueError('模型返回字段不完整或有多余字段')
        for k,v in obj.items():
            validate(v,schema['properties'][k])
    elif kind=='array':
        for item in obj:
            validate(item,schema['items'])


def environment(temp):
    keep={'SYSTEMROOT','WINDIR','SYSTEMDRIVE','PATH','PATHEXT','COMSPEC','TEMP','TMP','LOCALAPPDATA','APPDATA',
          'USERPROFILE','PROGRAMFILES','PROGRAMFILES(X86)','DEEPSEEK_API_KEY','DEEPSEEK_BASE_URL'}
    env={k:v for k,v in os.environ.items() if k.upper() in keep}
    env.update(DSH_HOME=str(Path(temp)/'dsh'),DSH_AGENTS_HOME=str(Path(temp)/'agents'))
    return env


def command():
    return [cli(),'--profile','headless','--patch',str(ROOT/'contracts'/'restricted.yml')]


def preflight():
    s=status()
    if not s['cli']:
        raise ValueError('请安装 DeepSeek Harness 桌面版或设置 MF_WECHAT_DSH')
    if not s['ready']:
        raise ValueError('请在本机配置 DEEPSEEK_API_KEY，检查服务地址，退出工作台后重新打开。导入与查阅仍可使用')
    with tempfile.TemporaryDirectory(prefix='mf-check-') as temp:
        r=subprocess.run(command()+['--dump-config'],capture_output=True,timeout=35,env=environment(temp),cwd=temp,creationflags=FLAGS)
        config=r.stdout.decode('utf8','replace')
        import re
        if r.returncode or not re.search(r'(?m)^- id: headless-runner\s*$',config):
            raise ValueError('DSH headless 配置不可用。请检查版本和命令路径')
        for block in re.split(r'(?m)^- id: ',config)[1:]:
            name=block.splitlines()[0].strip()
            if (name.startswith('tool-') and name not in ('tool-registry-native','tool-registry-ptc','tool-result-pruner')
                    or name in ('mcp-manager','agent-instructions','skill-filesystem')) and not re.search(r'(?m)^  disabled: true\s*$',block):
                raise ValueError('DSH 仍启用了工具，分析已停止。请检查版本和 restricted.yml')


def generate(payload,prompt,contract,timeout):
    check()
    schema=json.loads((ROOT/'contracts'/contract).read_text(encoding='utf-8'))
    text=prompt+'\n只返回一个符合下列 JSON Schema 的 JSON 对象，禁止解释、代码块或工具调用。\n'+dump(schema)+'\n资料如下\n'+dump(payload)
    with tempfile.TemporaryDirectory(prefix='mf-run-') as temp:
        cmd=command()+['--permission-mode','read-only','--approval-policy','never','-']
        p=subprocess.run(cmd,input=text.encode(),cwd=temp,env=environment(temp),
                         capture_output=True,timeout=timeout,creationflags=FLAGS)
        if p.returncode:
            err=p.stderr.decode(errors='ignore').lower()
            hint='分析凭据、模型权限和额度' if any(x in err for x in ('credential','unauthorized','quota','401','balance')) else '命令行版本、服务地址和网络'
            raise RuntimeError('DSH 分析失败，请检查'+hint)
        raw=p.stdout.decode('utf-8-sig').strip()
        if raw.startswith(chr(96)*3) and raw.endswith(chr(96)*3):
            raw=raw[3:-3].removeprefix('json').strip()
        result=json.loads(raw)
        validate(result,schema)
        return result
