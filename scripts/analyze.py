"""Build article-level counts, projections and the ranked evidence inventory."""
from collections import Counter, defaultdict
import json
import hashlib
import math
import re
from common import boundary_sheets, CHECKS, clean_class, decisions, LOSS, PROV, RANK, ROOT, rows, save, SCREEN

ARCHIVE, SAMPLE = 9_389_374, 1_000_000
ROLES = ["core", "result", "resource", "ancillary"]
LIMITS = {"65,536 rows": ["65,536 rows"], "256 columns": list(CHECKS)[1:3],
          "16,384 rows": list(CHECKS)[4:6], "Current limits": [list(CHECKS)[3]]}


def project(k):
    """Invert both tails of the hypergeometric sampling distribution for population K."""
    def cdf(t, K):
        if t < 0:
            return 0.
        log_p0 = sum(math.log1p(-SAMPLE/(ARCHIVE-j)) for j in range(K))
        term = prob = math.exp(log_p0)
        for x in range(min(t, K)):
            term *= (K-x)*(SAMPLE-x)/((x+1)*(ARCHIVE-K-SAMPLE+x+1))
            prob += term
        return prob

    def first_true(test):
        a,b=0,max(100,25*k+100)
        while not test(b):
            b*=2
        while a<b:
            mid=(a+b)//2
            if test(mid): b=mid
            else: a=mid+1
        return a
    return round(k*ARCHIVE/SAMPLE), first_true(lambda K:cdf(k-1,K)<=.975), first_true(lambda K:cdf(k,K)<.025)-1


def build(output=ROOT):
    dest=output/"analysis"
    dest.mkdir(exist_ok=True)
    (output/"data").mkdir(exist_ok=True)
    (output/"review").mkdir(exist_ok=True)
    dec=decisions()
    byp=defaultdict(dict)
    for (p,check),d in dec.items():
        byp[p][check]=d
    best=lambda labels:max(labels,key=RANK.get,default="")
    role={r["pmcid"]:r for r in rows(ROOT/"data/role-review.tsv")}
    stage={r["pmcid"]:r for r in rows(ROOT/"data/stage-review.tsv")}
    art={r["pmcid"]:r for r in rows(PROV/"articles.tsv")}
    cites={r["pmcid"]:r for r in rows(PROV/"citations.tsv")}
    cross={r["pmcid"]:r for r in rows(PROV/"crossref.tsv")}
    dates={r["pmcid"]:r["year"] for r in rows(SCREEN/"author-manuscript-years.tsv")}
    third={r["pmcid"]:r for r in rows(ROOT/"review/independent-read.tsv")}
    textcounts=rows(ROOT/"data/article-counts.tsv")
    cells=boundary_sheets()
    file_urls={(r["pmcid"],r["file"]):r["url"] for r in rows(PROV/"files.tsv")}
    packets=defaultdict(list)
    for p,check,file,sheet in cells:
        packets[p,check].append({"url":file_urls[p,file],"sheet":sheet or None})
    def reader_order(pair):
        return hashlib.sha256(("20261202|"+pair[0]+"|"+pair[1]).encode()).digest()
    save(output/"review/human-worksheet.tsv", (
        dict(packet=f"R{i:03d}",limit=k,attachment_manifest=f"https://pmc-oa-opendata.s3.amazonaws.com/metadata/{p}.{art[p]['version']}.json",
             files_and_sheets=json.dumps(packets[p,k],ensure_ascii=False),
             decision="",record_unit="",evidence="",alternative="")
        for i,(p,k) in enumerate(sorted(packets,key=reader_order),1)))
    save(output/"data/worksheets.tsv",(dict(pmcid=p,check=k,file=f,sheet=s) for p,k,f,s in cells))
    observations=[]
    for check,(firsts,second) in CHECKS.items():
        for which, names in [("first", firsts),("second",[second])]:
            for name in names:
                for row in rows(SCREEN/(name+".tsv")):
                    observations.append(dict(pmcid=row["pmcid"],check=check,reader=which,classification=clean_class(row["class"]),
                              file=row.get("file",""),sheet=row.get("sheet") or row.get("worksheets",""),
                              evidence=row["evidence"],source=name+".tsv"))
    save(output/"data/judgments.tsv",observations)
    inventory=[]
    for p,checks in byp.items():
        a=art[p]
        c1=best(d["first"] for d in checks.values())
        c2=best(d["second"] for d in checks.values() if "second" in d)
        matched=any(d["first"]==LOSS and d.get("second")==LOSS for d in checks.values())
        fmt=re.match(r"^(.*?)\.\s+((?:19|20)\d\d)\b",a["citation"] or "")
        year=fmt[2] if fmt else dates.get(p,"")
        text_checks=[r["text_evidence"] for r in textcounts if r["pmcid"]==p and r["class"]==LOSS]
        rr=role.get(p,{})
        st=stage.get(p,{})
        inventory.append(dict(pmcid=p,doi=a["doi"],title=a["title"],year=year,year_from_citation=bool(fmt),
           first_reader=c1,second_reader=c2 or "unread",same_limit_both=matched,
           independent_16k=third.get(p,{}).get("classification",""),
           limits=" | ".join(checks),loss_limits=" | ".join(k for k,d in checks.items() if d["first"]==LOSS),
           role=rr.get("role",""),role_reason=rr.get("reason",""),
           analysis_stage=st.get("stage","Unresolved" if p in role else ""),stage_evidence=st.get("evidence",""),
           stage_source=st.get("source",""),article_scope=" | ".join(dict.fromkeys(text_checks)),
           cited_by=cites[p]["cited_by"],citation_date=cites[p]["date"],openalex=cites[p]["work"],
           crossref_updates=cross.get(p,{}).get("updates",""),pmc=f"https://pmc.ncbi.nlm.nih.gov/articles/{p}/"))
    inventory.sort(key=lambda a:(a["first_reader"]!=LOSS, a["analysis_stage"]!="Restricted analysis supported",
                                 ROLES.index(a["role"]) if a["role"] in ROLES else len(ROLES),
                                 -int(a["cited_by"] or -1),a["pmcid"]))
    save(output/"data/inventory.tsv",inventory)
    estimates=[]
    for name, cs in {**LIMITS,"Any limit":list(CHECKS)}.items():
        subset={p:[d for k,d in group.items() if k in cs] for p,group in byp.items() if set(cs)&group.keys()}
        primary=sum(any(d["first"]==LOSS for d in ds) for ds in subset.values())
        consensus=sum(any(d["first"]==LOSS and d.get("second")==LOSS for d in ds) for ds in subset.values())
        p1,l,h=project(primary);p2,lo,hi=project(consensus)
        estimates.append(dict(limit=name,reviewed=len(subset),first=primary,first_projection=p1,first_low=l,first_high=h,
                              both=consensus,both_projection=p2,both_low=lo,both_high=hi))
    save(dest/"estimates.tsv",estimates)
    primary=[r for r in inventory if r["first_reader"]==LOSS]
    byyear={int(x["year"]):int(x["articles_with_a_measured_table"]) for x in rows(SCREEN/"sheet-limit-by-year.tsv") if x["year"].isdigit()}
    periods=[]
    for lo,hi in [(2009,2014),(2015,2018),(2019,2022),(2023,2026)]:
        group=[a for a in primary if a["year_from_citation"] and lo<=int(a["year"])<=hi]
        num=len(group);den=sum(byyear.get(y,0) for y in range(lo,hi+1))
        old=sum(any(k!=list(CHECKS)[3] and d["first"]==LOSS for k,d in byp[a["pmcid"]].items()) for a in group)
        current=sum(byp[a["pmcid"]].get(list(CHECKS)[3],{}).get("first")==LOSS for a in group)
        periods.append(dict(period=f"{lo}–{hi}",measured=den,probable=num,older=old,current=current,per_1000=round(1000*num/den,2)))
    save(dest/"periods.tsv",periods)
    near=Counter()
    for tag in ("development","held"):
        for r in rows(SCREEN/f"sheet-limit-{tag}-true-rows.tsv"):
            v=r["last_row_with_value"]
            if v.isdigit():near[int(v)]+=1
    save(dest/"pileup.tsv",({"last_filled_row":s,"tables":near[s]} for s in range(65436,65637)))
    summary=dict(reviewed_articles=len(byp),judgments=len(dec),first=len(primary),both=estimates[-1]["both"],
                 first_or_second=sum(r["first_reader"]==LOSS or r["second_reader"]==LOSS for r in inventory),
                 any_reader=sum(LOSS in (r["first_reader"],r["second_reader"],r["independent_16k"]) for r in inventory),
                 article_check_classes=dict(Counter(d["first"] for d in dec.values())),
                 roles=dict(Counter(r["role"] for r in primary)),stages=dict(Counter(r["analysis_stage"] for r in primary)),
                 independent_agree=sum(third[p]["classification"]==d["first"] for (p,k),d in dec.items() if k.startswith("16,384 rows")),
                 after2022=sum(int(a["year"])>=2023 for a in primary),hashed_files=sum(bool(a["sha256"]) for a in rows(PROV/"files.tsv")))
    (dest/"summary.json").write_text(json.dumps(summary,indent=2,sort_keys=True)+"\n")


if __name__=="__main__":
    build()
