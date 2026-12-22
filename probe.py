import json,subprocess,sys
P={"host":"127.0.0.1","port":8123,"username":"default","password":"password","database":"default","ssl_mode":"disable"}
p=subprocess.Popen([sys.argv[1]],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
def c(m,**k):
    p.stdin.write(json.dumps({"jsonrpc":"2.0","id":1,"method":m,"params":{"params":P,**k}})+"\n");p.stdin.flush()
    r=json.loads(p.stdout.readline());print("PROBE",m,json.dumps(k,ensure_ascii=False),"=>",json.dumps(r.get("result",r.get("error")),ensure_ascii=False));return r
q=lambda s,**k:c("execute_query",query=s,**k)
q("SELECT version()")
for op in ("delete","update"):
    q("DROP TABLE IF EXISTS default.pk"); q("CREATE TABLE default.pk (k String, v String) ENGINE=MergeTree ORDER BY k")
    q("INSERT INTO default.pk SELECT concat('a', char(63)), 'one mark' UNION ALL SELECT concat('a', char(63), char(63)), 'two marks'")
    q("SELECT k, v FROM default.pk ORDER BY k")
    if op=="delete": c("delete_record",schema="default",table="pk",pk_col="k",pk_val="a??")
    else: c("update_record",schema="default",table="pk",pk_col="k",pk_val="a??",col_name="v",new_val="edited")
    import time; time.sleep(3)
    q("SELECT k, v FROM default.pk ORDER BY k")
