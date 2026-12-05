"""Opt-in loopback ChatScript integration.

The existing learner owns knowledge, identity, and dispositions. The native
engine only supplies eligible conversational responses. No user text is sent
outside the local machine; no command inputs are forwarded to ChatScript.
"""
import hashlib
import re
import socket
import uuid

PIN="9f5eec4736ba22bd992a6498c1e0052e2a795125"
NO_MATCH="P2015_NO_MATCH"
_NO_MATCH_MARKER=re.compile(r"(?<!\w)p2015[ _]+no[ _]+match(?!\w)", re.I)
ELIGIBLE={"fallback","seed:5","seed:6","seed:7","seed:10","seed:11",
          "discourse:opinion","discourse:proposal","discourse:event-report",
          "discourse:desire","discourse:invitation","discourse:difficulty",
          "discourse:request","discourse:repair","discourse:condition",
          "discourse:apology","language:context-repair"}

def volley(port,user,bot,message,timeout=8):
    if any("\0" in x or "\x01" in x for x in (user,bot,message)):
        raise ValueError("Invalid protocol separator")
    if message.lstrip().startswith(":"):
        raise ValueError("Native commands are not accepted as dialogue")
    payload="\0".join((user,bot,message))+"\0"
    with socket.create_connection(("127.0.0.1",port),timeout=timeout) as sock:
        sock.settimeout(timeout)
        sock.sendall(payload.encode("utf-8"))
        chunks=[]
        size=0
        while True:
            data=sock.recv(8192)
            if not data: break
            chunks.append(data)
            size+=len(data)
            if size>131072: raise ValueError("Native reply exceeded limit")
    return b"".join(chunks).split(b"\0",1)[0].decode("utf-8",errors="replace").strip().strip("\xfe\xff").strip()

class NativeDialogue:
    def __init__(self,port=1025):
        self.port=int(port)
        self.sessions={}
        self.prefix=uuid.uuid4().hex[:12]
        self.errors=0
    def clear(self,speaker):
        self.sessions.pop(speaker,None)
    def choose(self,rule,text,reply,speaker,event):
        if rule not in ELIGIBLE or text.lstrip().startswith(":") or "\0" in text or "\x01" in text:
            self.clear(speaker)
            return None
        try:
            active=self.sessions.get(speaker)
            if active is None or active[0]!=event:
                user="p"+self.prefix+hashlib.sha256((speaker+uuid.uuid4().hex).encode()).hexdigest()[:16]
                volley(self.port,user,"pretorius","")
                self.sessions[speaker]=(event,user)
            else:
                user=active[1]
            candidate=volley(self.port,user,"pretorius",text)
            if not candidate or _NO_MATCH_MARKER.search(candidate) or "i don't know what to say" in candidate.casefold():
                self.clear(speaker)
                return None
            return candidate
        except (OSError,ValueError):
            self.errors+=1
            self.clear(speaker)
            return None
