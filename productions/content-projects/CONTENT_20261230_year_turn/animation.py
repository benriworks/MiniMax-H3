"""One approved shot at a time. Never submit twice when a receipt exists."""
import argparse, datetime, hashlib, json, os, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from tools.h3_api import H3Client, DEFAULT_API_BASE, build_generation_payload, wait_for_task, task_from_response

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("base", type=Path)
    parser.add_argument("shot")
    parser.add_argument("--confirm-billable",action="store_true")
    args=parser.parse_args()
    folder=args.base/'Source'/'v001'
    out=folder/args.shot
    ledger=out/'generation.json'
    source=out/'source.mp4'
    def store():
        tmp=ledger.with_suffix('.new')
        tmp.write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        tmp.replace(ledger)
    client=H3Client(os.environ["MINIMAX_API_KEY"],DEFAULT_API_BASE,timeout=100)
    if ledger.exists():
        meta=json.loads(ledger.read_text(encoding='utf-8'))
        if source.exists() and meta["state"]=="saved":
            assert digest(source)==meta["sha256"]
            print("verified",args.shot)
            return
        if not meta.get("task_id"):
            raise SystemExit("Unreconciled submission. Check account history before further work.")
    else:
        shot=json.loads((HERE/"cuts"/(args.shot+".json")).read_text(encoding="utf-8"))
        art=folder/shot["image"]
        payload=build_generation_payload(prompt=shot["prompt"],duration=shot["seconds"],resolution="2K",
                   ratio="adaptive",images=[("first_frame",str(art))])
        print(args.shot,shot["seconds"],"seconds, estimated USD",round(.13*shot["seconds"],2),flush=True)
        if not args.confirm_billable:
            return
        meta={"state":"pending_submission","model":payload["model"],"resolution":payload["resolution"],
              "image":art.name,"image_sha256":digest(art),"seconds":shot["seconds"],
              "requested":datetime.datetime.now(datetime.timezone.utc).isoformat()}
        out.mkdir(exist_ok=False)
        store()
        result=client.submit(payload)
        meta.update(state='accepted',task_id=result['task_id'])
        store()
    def report(status,_):
        if status!=meta["state"]:
            print(args.shot,status,flush=True)
            meta.update(state=status)
            store()
    task=task_from_response(wait_for_task(client,meta["task_id"],interval=8,timeout=1800,on_status=report)[0])
    meta.update(state="generated",usage=task.get('usage'),ratio=task.get("ratio"),provider_seconds=task["updated_at"]-task["created_at"])
    store()
    if not source.exists():
        client.download(task['content']['url'],source)
    meta.update(state="saved",bytes=source.stat().st_size,sha256=digest(source))
    store()
    print(args.shot,meta["bytes"],"bytes saved",flush=True)

if __name__=="__main__":
    main()
