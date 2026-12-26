"""可离线查看的虚构项目。再次打开时保留本人操作。"""
from relay import ROOT
from relay.domain import commit,personal,books
from relay.analysis.overview import prepare
from relay.domain.overview import publish
from relay.sources.importer import unpack,describe,ingest
from relay.store import BASE,atomic,home,project,rows,transaction,get,put,setting


def example():
    with project('demo'):
        if (home()/'relay.sqlite3').exists() and setting('demo_ready'):
            atomic(BASE/'active','demo')
            return
        pack=unpack([('demo.zip',(ROOT/'examples'/'示例群聊.zip').read_bytes())])
        import datetime as dt
        today=dt.date.today()
        for i,item in enumerate(next(iter(pack[0].values()))['items']):
            when=dt.datetime.combine(today-dt.timedelta(days=int(i<2)),dt.time(9,i+1))
            item['day']=when.date().isoformat()
            item['ts']=item['raw']['createTime']=int(when.timestamp())
        g=describe(pack)[0]
        ingest(pack,dict(group=g['id'],me=g['suggest'],first=g['first'],last=g['last']),demo=True)
        title='更新报名表'
        task='给报名表增加场次和人数，发到群里'
        fact='我提出更新报名表，完成后发群。'
        event=dict(task_id=0,title=title,area='读书会筹备',kind='个人承诺',fact=fact,refs=[1,2],actors=['我'],
                   owner='我',action=task,due='',remember=False,used_memory=False)
        with transaction() as c:
            batch=rows(c,'select * from messages where id<=2 and analyzed=0')
            version=get(c,'revision',0)
        if batch:
            commit(batch,dict(events=[event],media=[]),version)
        with transaction() as c:
            fields=[dict(key=k,text=v,events=[1]) for k,v in [('goal','统计每场参加人数'),('requirements',task),('progress',fact)]]
            books.apply_books(c,[dict(task=1,fields=fields,actions=[],links=[])],{'1':2})
            if not personal.latest(c,1,'核对'):
                personal.save(c,1,'核对','decide','核对是否由我更新报名表',fact,[1],'user')
            payload=prepare(c)
        if payload and payload['requested']:
            line='读书会报名'
            impact=dict(line=line,phrase='核对报名表分工',short='分工待核',evidence=[1],requires=0,condition='',needs='')
            record=dict(task=1,item='报名表',action=title,events=[1],refs=[1,2],happened='',effective='',
                        kind='待核',version='',result='报名表分工待核',detail=fact,impacts=[impact])
            publish(payload,dict(lines=[dict(name=line,tasks=[1],events=[1],reason='收集参会信息')],
                                 facts=[record],ignored=[],proposals=[]))
        with transaction() as c:
            put(c,'demo_ready',True)
