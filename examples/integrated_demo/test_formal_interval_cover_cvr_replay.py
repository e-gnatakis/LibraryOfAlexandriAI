"""Actual #48 portable formal CVR recheck and coordinated repinned attacks."""
import argparse,json,subprocess,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"scripts"))
import formal_interval_cover_cvr as f
import claim_research_packet as p
PIN="ac6a8695934c0ebb619bf7f27293138fb61f419a643798729789cdb4b27d1ab0"

def encode(doc):return json.dumps(doc,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def reid(record):
    record.pop("record_id",None)
    record["record_id"]="cvr:nonnegativity:"+p.digest(encode(record))
    return encode(record)+b"\n"


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--axiom-source",required=True,type=Path);args=parser.parse_args()
    a=args.axiom_source.resolve()
    result=f.verify(PIN,a)
    assert result["status"]=="ACTUAL_RECHECK_CONSISTENT"
    assert [r["recorded_status"] for r in result["rows"]]==["ACCEPTED","REJECTED"]
    assert [r["nonnegativity_established"] for r in result["rows"]]==[True,False]
    print("PASS actual portable formal interval proof and refutation CVR rechecks")
    base,env=f.command(a,"quarter-root-square")
    d=ROOT/f.BASE/"quarter-root-square"
    original_record=json.loads((d/"record.json").read_bytes())
    original_report=json.loads((d/"report.json").read_bytes())
    original_cert=json.loads((d/"certificate.json").read_bytes())
    with tempfile.TemporaryDirectory() as tmp:
        target=Path(tmp)
        def run(record,report=None,certificate=None,marker=None):
            argv=list(base)
            if certificate is not None:
                raw=encode(certificate)+b"\n";file=target/"certificate.json";file.write_bytes(raw)
                argv[argv.index("--certificate")+1]=str(file);argv[argv.index("--certificate-sha256")+1]=p.digest(raw)
                next(item for item in record["verification"]["subject"] if item["role"]=="certificate")["sha256"]=p.digest(raw)
                report["certificate_sha256"]=p.digest(raw)
            if report is not None:
                raw=encode(report)+b"\n";file=target/"report.json";file.write_bytes(raw)
                argv[argv.index("--report")+1]=str(file);argv[argv.index("--report-sha256")+1]=p.digest(raw)
                record["verification"]["report"]["sha256"]=p.digest(raw)
            raw=reid(record);file=target/"record.json";file.write_bytes(raw)
            argv[argv.index("--record")+1]=str(file);argv[argv.index("--record-sha256")+1]=p.digest(raw)
            actual=subprocess.run(argv,cwd=a,env=env,capture_output=True,timeout=60)
            assert actual.returncode==2 and not actual.stdout,(actual.returncode,actual.stdout,actual.stderr)
            if marker:assert marker in actual.stderr,actual.stderr
        def copy(value):return json.loads(json.dumps(value))
        cert=copy(original_cert);cert["leaves"][0]["coefficients"][0]["num"]=5
        run(copy(original_record),copy(original_report),cert,b"certificate Bernstein coefficient mismatch")
        print("PASS coordinated repinned false certificate/report/CVR rejected")
        cert=copy(original_cert);cert["leaves"].pop(0)
        run(copy(original_record),copy(original_report),cert)
        print("PASS coordinated repinned incomplete interval cover rejected")
        base,env=f.command(a,"false-negative")
        d=ROOT/f.BASE/"false-negative"
        cert=json.loads((d/"certificate.json").read_bytes());cert["counterexample"]["value"]["num"]=1
        run(json.loads((d/"record.json").read_bytes()),json.loads((d/"report.json").read_bytes()),cert)
        print("PASS coordinated repinned false witness rejected")
        base,env=f.command(a,"quarter-root-square")
        report=copy(original_report);report["scientific_truth_established"]=True
        run(copy(original_record),report,marker=b"report differs from fresh independent")
        print("PASS coordinated repinned report/CVR rejected")
        record=copy(original_record);record["trust_assumptions"].append("Fabricated canonical review")
        run(record,marker=b"record differs from independently reconstructed")
        print("PASS repinned invented record metadata rejected")
        record=copy(original_record);record["provenance"]["source_commit"]="0"*40
        run(record,marker=b"record differs from independently reconstructed")
        print("PASS repinned source revision differs from independent expected revision")
        record=copy(original_record);record["verification"]["completed_at"]="2000-01-01T00:00:00+00:00";record["created_at"]=record["verification"]["completed_at"]
        run(record,marker=b"completion precedes start")
        print("PASS repinned impossible timestamp order rejected")
        # A known-true resource result is not a formal certificate or CVR.
        resource=ROOT/f.formal.BASE/"non-dyadic-root"
        assertion=ROOT/f.formal.BASE/"non-dyadic-root-assertion.json"
        report=resource/"creation.json"
        out=target/"resource-output"
        argv=[sys.executable,"-B","-m","axiom.interval_record","export",str(assertion),
            "--input-sha256",p.digest(assertion.read_bytes()),"--schema-sha256",f.formal.SCHEMA,
            "--certificate",str(report),"--certificate-sha256",p.digest(report.read_bytes()),
            "--certificate-schema-sha256",f.formal.CERT_SCHEMA,"--cvr-schema-sha256",f.CVR_SCHEMA,
            "--claim-id","library-interval-non-dyadic-root","--source-commit",f.AXIOM_COMMIT,
            "--expect-status","ACCEPTED","--output-dir",str(out)]
        actual=subprocess.run(argv,cwd=a,env=env,capture_output=True,timeout=60)
        assert actual.returncode==2 and not actual.stdout and not out.exists(),actual.stderr
        print("PASS known-true resource nonproof cannot produce formal CVR")

if __name__=="__main__":main()
