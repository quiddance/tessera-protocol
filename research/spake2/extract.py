"""Extract just the public numeric test inputs and expected outputs locally."""
import hashlib
import pathlib
import re

doc = pathlib.Path('rfc9382.txt').read_bytes()
if hashlib.sha256(doc).hexdigest() != '057d9b93d198b2ad23cbf64d841bef6fb99b6f9817822d9b994c6159105db625':
    raise SystemExit("Check RFC 9382 text edition before testing")
cases = doc.decode().split(" spake2: A=")[1:]
assert len(cases)==4
for case in cases:
    a,b = re.match("'([^']*)', B='([^']*)'",case).groups()
    fields = {k:''.join(v.split()) for k,v in re.findall(r'^ ([\w ]+) = 0x([0-9a-f]+(?:\n [0-9a-f]+(?=\n))*)',case,re.M)}
    print('|'.join([a,b]+[fields[k] for k in ['w','x','y','pA','pB','Ke','A conf','B conf']]))
