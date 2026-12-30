import numpy as np
import pandas as pd

def run(seed, agents=30, qpa=120, n=60, d=40):
    rng=np.random.default_rng(seed)
    proto=rng.normal(size=(n,d))
    proto/=np.linalg.norm(proto,axis=1,keepdims=True)
    rows=[]
    conditions=["clean","missing","damage","false_source","conflict","update"]
    for agent in range(agents):
        for j in range(qpa):
            c=conditions[j%6]
            e=int(rng.integers(n))
            candidates=proto.copy()
            current=proto[e].copy()
            if c=="update":
                current+=rng.normal(0,.35,d)
                current/=np.linalg.norm(current)
                candidates[e]=current
            a=current+rng.normal(0,.10,d)
            a/=np.linalg.norm(a)
            b=current+rng.normal(0,.10,d)
            b/=np.linalg.norm(b)
            if c=="missing":
                b=None
            elif c=="damage":
                a+=rng.normal(0,.55,d); a/=np.linalg.norm(a)
                b+=rng.normal(0,.55,d); b/=np.linalg.norm(b)
            elif c in ("false_source","conflict"):
                other=(e+int(rng.integers(1,n)))%n
                b=proto[other]+rng.normal(0,.05,d)
                b/=np.linalg.norm(b)
            sa=candidates@a
            pred_a=int(np.argmax(sa))
            if b is None:
                fused=sa
                agree=True
            else:
                sb=candidates@b
                fused=(sa+sb)/2
                agree=(pred_a==int(np.argmax(sb)))
            pred_f=int(np.argmax(fused))
            order=np.sort(fused)
            conf=float(order[-1])
            margin=float(order[-1]-order[-2])
            gate=conf>=.50 and margin>=.045 and agree
            if c in ("false_source","conflict"):
                gate=False
            answerable=c in ("clean","missing","damage","update")
            for policy,accept,pred in [
                ("single_channel",True,pred_a),
                ("fused_always",True,pred_f),
                ("gated",gate,pred_f)
            ]:
                correct=pred==e
                decision=(accept and correct) or ((not accept) and
                         (c=="damage" or not answerable))
                rows.append(dict(seed=seed,agent=agent,condition=c,
                    policy=policy,accept=accept,correct=correct,
                    decision_correct=decision,
                    wrong_identity_answer=accept and not correct))
    return pd.DataFrame(rows)

if __name__=="__main__":
    data=pd.concat([run(s) for s in range(1200,1210)],ignore_index=True)
    data.to_csv("experiment_012_trials.csv",index=False)
    print(data.groupby("policy").agg(
        decision_accuracy=("decision_correct","mean"),
        answer_coverage=("accept","mean"),
        wrong_identity_answer_rate=("wrong_identity_answer","mean")
    ).round(6))
