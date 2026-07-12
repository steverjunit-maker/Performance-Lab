# Lightweight FIT record parser used by Performance Lab Beta 0.5.
# Parses standard FIT record messages for timestamp, power, HR, and cadence.
import struct, datetime
BASE = {
    0x00: ('enum','B',1), 0x01:('sint8','b',1), 0x02:('uint8','B',1),
    0x83:('sint16','h',2),0x84:('uint16','H',2),0x85:('sint32','i',4),0x86:('uint32','I',4),
    0x07:('string',None,1),0x88:('float32','f',4),0x89:('float64','d',8),0x0A:('uint8z','B',1),0x8B:('uint16z','H',2),0x8C:('uint32z','I',4),0x0D:('byte','B',1),0x8E:('sint64','q',8),0x8F:('uint64','Q',8),0x90:('uint64z','Q',8)
}
INVALID = {'B':0xFF,'b':0x7F,'H':0xFFFF,'h':0x7FFF,'I':0xFFFFFFFF,'i':0x7FFFFFFF,'q':0x7FFFFFFFFFFFFFFF,'Q':0xFFFFFFFFFFFFFFFF}
FIT_EPOCH = datetime.datetime(1989,12,31,tzinfo=datetime.timezone.utc)

def decode_val(raw, base_type, endian):
    typ, fmt, _ = BASE.get(base_type, BASE.get(base_type & 0xDF, (None,None,None)))
    if typ == 'string':
        return raw.split(b'\x00')[0].decode('utf-8','ignore')
    if fmt is None:
        return None
    size = struct.calcsize(fmt)
    if len(raw) < size: return None
    vals=[]
    for i in range(len(raw)//size):
        v=struct.unpack(endian+fmt, raw[i*size:(i+1)*size])[0]
        inv=INVALID.get(fmt)
        if inv is not None and v==inv: v=None
        vals.append(v)
    return vals[0] if len(vals)==1 else vals

def parse_fit_records(path):
    data=open(path,'rb').read()
    if len(data) < 14: return []
    hlen=data[0]
    data_size=struct.unpack('<I', data[4:8])[0]
    pos=hlen; end=min(len(data), hlen+data_size)
    defs={}; rows=[]; last_ts=None
    while pos < end:
        hdr=data[pos]; pos += 1
        if hdr & 0x80:  # compressed timestamp data header
            local=(hdr>>5)&0x3; off=hdr & 0x1f; d=defs.get(local)
            if not d: break
            values={}
            for fd in d['fields']:
                raw=data[pos:pos+fd['size']]; pos += fd['size']
                values[fd['num']]=decode_val(raw, fd['base'], d['endian'])
            if d.get('dev_size'): pos += d['dev_size']
            if last_ts is not None:
                base=int(last_ts); candidate=(base & ~0x1f)+off
                if candidate <= base-16: candidate += 32
                values[253]=candidate; last_ts=candidate
            if d['global']==20: rows.append(values)
            continue
        is_def=bool(hdr & 0x40); local=hdr & 0x0f
        if is_def:
            if pos+5 > end: break
            pos += 1  # reserved
            arch=data[pos]; pos += 1
            endian='>' if arch else '<'
            global_msg=struct.unpack(endian+'H', data[pos:pos+2])[0]; pos += 2
            n=data[pos]; pos += 1
            fields=[]
            for _ in range(n):
                if pos+3 > end: break
                fields.append({'num':data[pos], 'size':data[pos+1], 'base':data[pos+2]}); pos += 3
            dev_size=0
            if hdr & 0x20:
                nd=data[pos]; pos += 1
                for _ in range(nd):
                    if pos+3 > end: break
                    dev_size += data[pos+1]; pos += 3
            defs[local]={'global':global_msg,'fields':fields,'endian':endian,'dev_size':dev_size}
        else:
            d=defs.get(local)
            if not d: break
            values={}
            for fd in d['fields']:
                raw=data[pos:pos+fd['size']]; pos += fd['size']
                values[fd['num']]=decode_val(raw, fd['base'], d['endian'])
            if d.get('dev_size'): pos += d['dev_size']
            if d['global']==20:
                ts=values.get(253)
                if ts is not None: last_ts=ts
                rows.append(values)
    out=[]; first_ts=None
    for r in rows:
        ts=r.get(253)
        if ts is None: continue
        if first_ts is None: first_ts=float(ts)
        out.append({
            'time_s': round(float(ts)-first_ts, 3),
            'timestamp': (FIT_EPOCH+datetime.timedelta(seconds=float(ts))).isoformat(),
            'power_w': r.get(7),
            'hr_bpm': r.get(3),
            'cadence_rpm': r.get(4),
            'distance_m': (float(r.get(5))/100.0) if r.get(5) is not None else None,
            'speed_mps': (float(r.get(73))/1000.0) if r.get(73) is not None else ((float(r.get(6))/1000.0) if r.get(6) is not None else None),
        })
    return out
