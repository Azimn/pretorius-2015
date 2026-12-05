"""Fixed local diagnostic commands, used only in the isolated test server."""
import json
import socket

COMMANDS=[
    ":prepare Go on.",
    ":prepare Carry on.",
    ":prepare Now, where were we?",
    ":prepare I see.",
    ":prepare Good evening, Doctor.",
    ":prepare Never mind.",
    ":prepare Have you ever been to Paris?",
    ":testpattern (< ~p_continue >) Go on.",
    ":testpattern (< go on >) Go on.",
    ":testpattern (<< go on >>) Go on.",
    ":testpattern (< ~p_continue >) Continue.",
    ":testpattern (<< ~p_continue >>) Carry on.",
    ":testpattern (< i see >) I see.",
    ":testpattern (<< i see >>) I see.",
    ":testtopic ~ref_semantic Good evening, Doctor.",
    ":testtopic ~ref_semantic Never mind.",
    ":testtopic ~ref_semantic Have you ever been to Paris?",
    ":verify pattern ~ref_semantic"
]
def diagnose(port,out):
    rows=[]
    for command in COMMANDS:
        with socket.create_connection(("127.0.0.1",port),timeout=10) as sock:
            sock.sendall(("\0".join(("diagnostic","pretoriusref",command))+"\0").encode())
            chunks=[]
            while True:
                part=sock.recv(8192)
                if not part: break
                chunks.append(part)
                if sum(map(len,chunks))>262144: raise RuntimeError("diagnostic reply too large")
        reply=b"".join(chunks).split(b"\0",1)[0].decode(errors="replace")
        row={"diagnostic":command,"result":reply}
        rows.append(row)
        print(json.dumps(row,ensure_ascii=False),flush=True)
    (out/"diagnostics.json").write_text(json.dumps(rows,indent=2),encoding="utf-8")
