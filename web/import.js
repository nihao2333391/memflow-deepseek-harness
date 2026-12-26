'use strict'
let pendingUpload=null,analysisScope=null
function welcome(){
 const r=data.local.runner
 return `<section class="welcome"><div class="eyebrow">接力  /  微信项目</div>
 <h1>从一段群聊，理清下一步</h1>
 <p>先用虚构的读书会试一遍，或选一份自己的微信导出文件。<br>接力将记录保存在本机。你确认分析范围后，才会向模型发送文字。</p>
 <div class="actions">${btn('demo','体验虚构示例',0,'primary')}${btn('upload','导入群聊',0,'outline')}${btn('guide','怎样从微信导出？')}</div></section>
 <section class="trail"><div><b>01　选群与日期</b><p>打开 JSON 或 ZIP，核对群标识和本人身份。</p></div>
 <div><b>02　查阅本机记录</b><p>按日期合并正文。附件另存，缺失项可补齐。</p></div>
 <div><b>03　按需分析</b><p>在任务书中核对依据，决定要接手哪些事。</p></div></section>
 <div class="localbar">${tag('本机归档可用','good')} ${tag(r.cli?'已找到 DSH':'待安装 DSH',r.cli?'good':'warn')}
 ${tag(r.ready?'已检测到分析配置':'分析凭据待配置',r.ready?'info':'warn')} ${nav('sync','查看设置')}</div>`
}
function localBanner(){
 const s=data.status,l=data.local
 return `<div class="localbar">${l.key==='demo'?tag('虚构示例','info'):''} ${esc(l.first)} 至 ${esc(l.last)}
 · ${s.total} 条 · 已分析 ${s.analyzed} 条 ${btn('messages','查看原文')}${btn('projects','切换项目')}
 ${s.run?.stage?nav('sync',esc(s.run.stage)):''}</div>
 ${l.key==='demo'?'<p class="hint">试着在 DSH 里问「请用接力微信项目查一下，读书会有哪些分工需要我核对？」</p>':''}
 ${!data.tasks.length?'<p class="hint">本机记录已就绪。点击右上角“分析”选择日期和查看发送范围。</p>':''}`
}
function settings(){
 const s=data.status,l=data.local,r=l.runner
 return `<h1>本机与设置</h1>
 <div class="sync-block"><div class="row apart"><h2>${esc(s.project)}</h2>${btn('projects','切换项目')}</div>
 ${s.bound?localBanner()+'<p class="location">'+esc(l.folder)+'</p>':'<p>可以先体验示例。</p>'}
 ${btn('upload','导入群聊',0,'outline')} ${btn('guide','导出指南')}</div>
 <div class="sync-block"><h2>DeepSeek Harness 分析</h2>
 <p>${r.cli?'已找到 DSH 命令行。':'请安装 DSH Windows 桌面版。'} ${r.ready?'已检测到分析凭据，实际连接在分析时检查。':'请按《先读我》配置 DEEPSEEK_API_KEY，再退出工作台并重新打开。'}</p>
 <p class="sub">目标服务　${esc(r.endpoint)}。每次只分析你确认的范围。</p>${s.bound?btn('sync','选择分析范围',0,'primary'):''}</div>
 ${s.bound?`<div class="sync-block"><h2>MemoraX 项目记忆　${tag(s.memory_enabled?'已启用':'已关闭')}</h2>
 <p>配置后可主动查询，点击同步会把提炼的工作事件发送到 platform.memoraxai.com。</p>
 ${btn('key',s.memory_configured?'更新项目凭据':'配置项目凭据',0,'outline')}
 ${s.memory_configured?btn(s.memory_enabled?'pauseMemory':'resumeMemory',s.memory_enabled?'暂停':'启用'):''}
 ${s.memory_enabled?btn('flush','同步工作事件'):''}</div>`:''}
 ${art('最近操作',extra.map(x=>`<p><b>${esc(x.stage)}</b>　${esc(x.started.replace('T',' '))}<br>${esc(x.note)}</p>`).join('')||empty('暂无记录'))}
 ${btn('quit','退出工作台',0,'outline')}`
}
const options=(rows,selected)=>rows.map(([id,label])=>`<option value="${esc(id)}" ${id===selected?'selected':''}>${esc(label)}</option>`).join('')
const dates=(first,last)=>`<div class="datepair"><label>起始日<input id="first" type="date" value="${esc(first)}"></label><label>结束日<input id="last" type="date" value="${esc(last)}"></label></div>`
const range=()=>({first:$('#first').value,last:$('#last').value})
function selectedGroup(){
 const g=pendingUpload.groups.find(x=>x.id===$('#group').value)
 $('#range').innerHTML=`<p>共 ${g.count} 条。日期包含首尾两天，使用电脑时区。</p>${dates(g.first,g.last)}
 <label>我在群里的身份<select id="me">${options([['','请选择本人'],...g.people.map(([k,v])=>[k,v+' · '+k])],g.suggest)}</select></label>
 ${g.conflict?'<p>本人标记冲突，请重新核对源文件。</p>':''}
 <p class="sub">请确认群和账号标识。相同标识会合并到已有项目。</p>`
}
async function activate(key){
 const target=new URLSearchParams(location.search).get('project')
 if(target===key&&location.hash.startsWith('#task/')){location.reload();return}
 history.replaceState(null,'','/#mine')
 location.reload()
}
const localOps={
 guide(){
  modal('从微信到接力',`<ol class="guide"><li>选一个已获准整理的群，确定日期与附件类型。只在自己的电脑上操作。</li>
  <li>使用已有的授权导出功能。需要第三方工具时，先读包内《微信导出指南》，核对 Windows 版本、发布来源、签名和可用格式。</li>
  <li>在会话列表选中该群，选择时间段和 JSON。需要附件时勾选对应类型，保留目录或一起导出为 ZIP。</li>
  <li>在保存文件夹检查群、首尾时间和附件。TXT 请重新选择 JSON。可对照 examples 文件夹里的示例。</li>
  <li>回到这里选文件，本机预览后再确认导入。请勿把原始聊天发给 AI。</li></ol>${btn('upload','选择本机文件',0,'primary')}`)
 },
 upload(){
  modal('导入群聊',`<div class="localform"><label>微信导出文件<input type="file" id="sourceFile" accept=".json,.zip"></label>
  <label>配套附件（单独选择 JSON 时可选）<input id="assets" type="file" multiple></label></div>
  <p class="sub">本机预览，合计上限 160 MB。ZIP 请保留原始目录。预览 10 分钟后过期。</p>
  <div class="actions">${btn('preview','预览会话',0,'primary')}${btn('guide','查看导出指南')}</div>`)
 },
 async preview(){
  const file=$('#sourceFile').files[0]
  if(!file)throw Error('请先选一个 JSON 或 ZIP')
  const list=[file,...$('#assets').files]
  if(list.reduce((n,f)=>n+f.size,0)>160*1024*1024)throw Error('文件合计超过 160 MB，请按日期分批')
  const header=new TextEncoder().encode(JSON.stringify(list.map(f=>[f.name,f.size])))
  const prefix=new DataView(new ArrayBuffer(4));prefix.setUint32(0,header.length)
  const res=await fetch('/api/preview',{method:'POST',headers:{'X-Memflow':data.token},body:new Blob([prefix,header,...list])})
  const result=await res.json()
  if(!res.ok)throw Error(result.detail||'文件读取失败')
  if(!$('#dialog').open||!$('#sourceFile'))return
  pendingUpload=result
  modal('核对群和本人',`<div class="localform"><label>本次只导入一个群<select id="group">${options(result.groups.map(g=>[g.id,g.label+' · '+g.group+(g.account?' · '+g.account:'')]))}</select></label>
  <div id="range"></div></div><div class="actions">${btn('import','确认导入本机',0,'primary')}${btn('close','取消')}</div>`)
  $('#group').onchange=selectedGroup
  selectedGroup()
 },
 async import(){
  const r=await api('import',{code:pendingUpload.code,group:$('#group').value,me:$('#me').value,...range()})
  pendingUpload=null
  data.local.key=r.key
  history.replaceState(null,'','/#mine')
  modal(r.stage,`<p>${esc(r.note)}</p><p>正文、原始 JSON 和导入清单已保存在</p><p class="location">${esc(r.folder)}</p>
   <p>缺附件可重新导入带附件的同一份记录。需要模型整理时，请另行点击“分析”。</p>${btn('enter','查看项目',0,'primary')}`)
  $('#dialog').addEventListener('close',()=>activate(r.key),{once:true})
 },
 enter(){ $('#dialog').close() },
 async demo(){const r=await api('demo',{});activate(r.key)},
 async projects(){
  const s=await api('state')
  const requested=new URLSearchParams(location.search).get('project')
  const catalog=s.local.catalog
  modal('切换项目',`<p>工作台与 DSH 查询使用相同的当前项目。</p>
  ${catalog.length?`<div class="localform"><label>群、群标识和账号<select id="catalog">${options(catalog.map(x=>[x.key,x.label+' · '+x.group+' · '+x.me]),requested||s.local.key)}</select></label></div>${btn('switch','打开所选项目',0,'primary')}`:''}
  ${btn('demo','打开虚构示例')} ${btn('upload','导入群聊')}`)
 },
 async switch(){const r=await api('switch',{key:$('#catalog').value});activate(r.key)},
 async messages(page){
  const list=await api('messages?page='+page)
  modal('本机原文 · 第 '+(page+1)+' 页',`<div class="actions">${page?btn('messages','上一页',page-1):''}${(page+1)*40<data.status.total?btn('messages','下一页',page+1):''}</div>`+
    list.map(m=>`<article class="sourceRow"><b>${esc(m.name)}</b>　${esc(m.time)}　#${m.id}　${esc(m.state)}<pre>${esc(m.body)}</pre></article>`).join(''))
 },
 sync(){
  const l=data.local
  modal('选择分析范围',`<h3>${esc(data.status.project)}</h3><div class="localform">${dates(l.pending||l.first,l.last)}</div>
  <p>按时间从早到晚选取待分析消息，每次最多 95 条，约 2.35 万字。过长单条会节选首尾。后续批次需重新确认。</p>
  ${btn('scope','预览发送范围',0,'primary')}`)
 },
 async scope(){
  const s=analysisScope=await api('scope',range()),r=data.local.runner
  modal('确认本次分析',`<h3>${esc(data.status.project)}</h3><p>${s.count?esc(s.since)+' 至 '+esc(s.until)+'<br>本批 '+s.count+' 条，将发送 '+s.sent+' 条文字。':'没有待分析消息。可重试更新已有任务书与全景。'}</p>
   <p>DSH 会发送替换成员名后的文本、时间、引用编号、已有任务摘要和工作事件。会跳过系统消息、表情和原始附件。文字中仍可能包含个人信息。</p>
   <p>模型服务　<b>${esc(r.endpoint)}</b><br>一次整理可能调用模型多次，产生费用。模型服务和 DSH 可能保留请求记录。</p>
   ${r.ready?(s.count||data.tasks.length?btn('analyze','确认并交给 DSH 分析',0,'primary'):'所选日期内没有待分析内容。'):'<p class="hint">请按《先读我》配置 DSH 命令行和 DEEPSEEK_API_KEY，退出工作台再打开。本机归档可继续使用。</p>'}
   ${btn('close','取消')}`)
 },
 async analyze(){await api('analyze',analysisScope);$('#dialog').close();toast('已开始本次分析。可在本机与设置查看进度');await load(true)},
 flush(){modal('同步到 MemoraX','<p>发送本项目排队中的工作事件，每次最多处理 15 项。请先核对记录和项目凭据。</p>'+btn('sendMemory','确认同步',0,'primary'))},
 async sendMemory(){await api('action',{op:'flush'});$('#dialog').close();await load(true)},
 async quit(){await api('stop',{});document.body.innerHTML='<main class="welcome"><h1>工作台已退出</h1><p>本机项目已保留，可以关闭此页。</p></main>'}
}
document.addEventListener('DOMContentLoaded',()=>{
 $('#dialog').addEventListener('close',()=>{
  if(pendingUpload){pendingUpload=null;api('cancel',{}).catch(()=>{})}
 })
})
