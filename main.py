"""Compare supplied suggestion review metadata with a current synthetic snapshot."""
import json
import sys

def require(ok,msg):
    if not ok:
        raise ValueError(msg)

def token(v):
    return isinstance(v,str) and bool(v.strip()) and v.strip()==v

def shape(v,keys):
    return isinstance(v,dict) and set(v)==set(keys)

def unique_object(pairs):
    d={}
    for k,v in pairs:
        require(k not in d,"duplicate JSON key")
        d[k]=v
    return d

def indexed(items,fields,key_fields):
    require(isinstance(items,list),"expected array")
    result={}
    for row in items:
        require(shape(row,fields),"invalid record")
        require(all(token(row[k]) for k in fields),"invalid record value")
        key=tuple(row[k] for k in key_fields)
        require(key not in result,"duplicate record")
        result[key]=row
    return result

def audit(data):
    require(shape(data,["sessions","suggestions","reviews"]),"invalid schema")
    sessions=indexed(data["sessions"],["session","controller","epoch","task_revision"],["session"])
    suggestions=indexed(data["suggestions"],["session","suggestion","revision"],["session","suggestion"])
    require(bool(suggestions),"no suggestions")
    reviews=indexed(data["reviews"],["session","suggestion","revision","reviewer","epoch","task_revision","decision"],["session","suggestion"])
    require(all(r["decision"] in ("accepted","declined","pending") for r in reviews.values()),"invalid review decision")
    rows=[]
    for key,s in sorted(suggestions.items()):
        session=sessions.get((s["session"],))
        review=reviews.get(key)
        reasons=[]
        if session is None:
            reasons.append("SESSION_CONTEXT_MISSING")
        if review is None:
            reasons.append("REVIEW_MISSING")
        else:
            if review["decision"]!="accepted":
                reasons.append("NO_ACCEPTED_REVIEW")
            if review["revision"]!=s["revision"]:
                reasons.append("SUGGESTION_REVISION_MISMATCH")
            if session is not None:
                for observed,expected,reason in (
                    (review["reviewer"],session["controller"],"REVIEWER_MISMATCH"),
                    (review["epoch"],session["epoch"],"CONTROLLER_EPOCH_MISMATCH"),
                    (review["task_revision"],session["task_revision"],"TASK_REVISION_MISMATCH"),
                ):
                    if observed!=expected:
                        reasons.append(reason)
        rows.append({"session":key[0],"suggestion":key[1],"status":"HOLD" if reasons else "MATCHED_CONTEXT","reasons":reasons})
    matched=sum(r["status"]=="MATCHED_CONTEXT" for r in rows)
    return {"status":"HOLD" if matched<len(rows) else "MATCHED_CONTEXT",
            "matched":matched,"held":len(rows)-matched,"unused_reviews":len(set(reviews)-set(suggestions)),
            "suggestions":rows}

def main():
    if len(sys.argv)!=2:
        print("Usage: python main.py fixture.json",file=sys.stderr);return 2
    try:
        with open(sys.argv[1],encoding="utf-8") as f:
            out=audit(json.load(f,object_pairs_hook=unique_object))
    except (ValueError,OSError,RecursionError) as exc:
        print("Invalid input:",exc,file=sys.stderr);return 2
    print(json.dumps(out,indent=2))
    return 0 if out["status"]=="MATCHED_CONTEXT" else 1

if __name__=="__main__":
    sys.exit(main())
