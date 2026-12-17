"""Run and independently check the assembled per-frame bridge on live replay RAM."""
import hashlib
import json
import struct
from cpu_hunks import load_hunks
from unicorn.m68k_const import *

class RaceFrameBridge:
    def __init__(self, game):
        self.game, self.u, self.R = game, game.u, game.R
        module, bases = load_hunks(self.R / 'build/race_frame1x1.hunk', start=0x340000)
        self.entry = struct.unpack('>I', module.mem_read(bases[0], 4))[0]
        self.u.mem_map(0x340000, 0x40000)
        self.u.mem_write(0x340000, bytes(module.mem_read(0x340000, 0x10000)))
        self.dst, self.config, self.stack = 0x350100, 0x370000, 0x37f000
        self.track = (self.R / 'analysis/candidate-palette.rgb').read_bytes()
        self.palette = (self.R / 'build/integration-palette.rgb').read_bytes()
        colors = [self.palette[i:i+3] for i in range(0, 768, 3)]
        self.mapping = bytes(colors.index(self.track[i:i+3]) for i in range(0, 768, 3))
        self.hlut = (self.R / 'build/integration-hud-lut.bin').read_bytes()
        self.clut = (self.R / 'build/integration-cockpit-lut.bin').read_bytes()
        self.u.mem_write(0x371000, self.mapping)
        self.u.mem_write(0x371100, self.hlut)
        self.u.mem_write(0x371180, self.clut)
        self.out = self.R / 'analysis/race-frame1x1'
        self.out.mkdir(exist_ok=True)
        self.results = []
        self.records = []
        self.object_pool = bytearray()
        self.object_images = {}

    def word(self, p):
        return struct.unpack('>H', self.u.mem_read(p, 2))[0]

    def long(self, p):
        return struct.unpack('>I', self.u.mem_read(p, 4))[0]

    def draw(self, out, even, odd, x, y, rows, lut):
        a = bytes(self.u.mem_read(even, rows*16))
        b = bytes(self.u.mem_read(odd, rows*16)) if odd else bytes(rows*16)
        for r in range(rows):
            for c in range(64):
                if not (0 <= x+c < 320 and 0 <= y+r < 200):
                    continue
                by, bit = c//8, 7-c%8
                value = sum(((data[r*16+offset+by] >> bit) & 1) << n
                            for n, (data, offset) in enumerate(((a,0),(a,8),(b,0),(b,8))))
                if value:
                    out[(y+r)*320+x+c] = lut[value]

    def render(self, tick, objects=()):
        u, base, cop = self.u, self.game.base, self.game.bases[24]
        (self.out/f'objects-{tick:03}.json').write_text(json.dumps(objects,indent=2)+'\n')
        camera = struct.unpack('>5i', u.mem_read(base+0x8494, 20))
        h, x, y, height, angle = camera
        texture_ptr, trig_ptr = self.long(base+0xc83e), self.long(base+0xc864)
        source = self.long(base+0x7146)
        raw = getattr(self.game, 'pre_object_frame', bytes(u.mem_read(source,25600)))
        source = 0x360000
        u.mem_write(source,raw)
        texture = bytes(u.mem_read(texture_ptr, 0x80000))
        trig = [struct.unpack('>i', u.mem_read(trig_ptr+k*0x1000+angle*4, 4))[0] for k in range(4)]
        heads = [(self.word(cop+0x46+n*8)<<16)|self.word(cop+0x4a+n*8) for n in range(8)]
        pairs = []
        for pair in range(3):
            pos, ctl = self.word(cop+0x616+pair*8), self.word(cop+0x62e+pair*8)
            yy, end = (pos>>8)|((ctl&4)<<6), (ctl>>8)|((ctl&2)<<7)
            if not yy or end <= yy:
                pairs.append((0,0,0,0,0))
                continue
            p = cop+0x67c+pair*16
            even, odd = (self.word(p+2)<<16)|self.word(p+6), (self.word(p+10)<<16)|self.word(p+14)
            pairs.append((even, odd, ((pos&255)<<1)+(ctl&1)-128, yy-65, end-yy))
        expected = bytearray(64000)
        signed = lambda v: (v+0x80000000)%0x100000000-0x80000000
        for row in range(200):
            row2 = row-98
            if row2 >= h*2:
                line = bytes(raw[(row//2)*256+48+c//2] for c in range(320))
            else:
                den = row2-2*h
                q = (abs(height*2)//abs(den))*(-1 if (height<0)!=(den<0) else 1)
                dy, dx = signed(trig[0]*q)>>11, signed(trig[1]*q)>>4
                sx = signed(-(signed(trig[2]*q-x-0x10000000)>>4))
                sy = signed(trig[3]*q-y+0x20100000)>>11
                line = bytearray()
                for _ in range(160):
                    sx, sy = signed(sx-dx), signed(sy-dy)
                    for xx, yy in ((sx,sy), (signed(sx-(dx>>1)), signed(sy-(dy>>1)))):
                        line.append(texture[((yy&0x7fe00)+(xx>>16))&0x7ffff])
            expected[(199-row)*320:(200-row)*320] = bytes(self.mapping[v] for v in line)
        terrain = bytes(expected)
        object_states = [bytes.fromhex(o['state']) for o in objects]
        assert len(object_states) <= 32
        for state in object_states:
            v = struct.unpack('>19i', state[:76])
            src = v[0] & 0xffffffff
            cx,cy,cw,ch,ax,ay,ox,oy = [a*2 for a in v[2:10]]
            w,h = [a*2 for a in v[12:14]]
            sw,sh,key = v[16],v[17],v[18]&255
            transparent,transpose,flipx,flipy = state[76:80]
            if not (0<w<=2048 and 0<h<=2048):
                continue
            pixels = bytes(u.mem_read(src,sw*sh))
            nx,ny = (h,w) if transpose else (w,h)
            sx,sy = min(65535,(65536+nx//2)//nx)*sw,min(65535,(65536+ny//2)//ny)*sh
            for yy in range(max(cy,ay+oy), min(cy+ch,ay+oy+h)):
                for xx in range(max(cx,ax+ox),min(cx+cw,ax+ox+w)):
                    dx,dy = xx-ax-ox,yy-ay-oy
                    ix,iy = (dy,dx) if transpose else (dx,dy)
                    fx,fy = ix*sx,iy*sy
                    if flipx: fx=sw*65536-1-fx
                    if flipy: fy=sh*65536-1-fy
                    pixel = pixels[(fy>>16)*sw+(fx>>16)]
                    if not transparent or pixel!=key:
                        expected[(199-yy)*320+xx] = self.mapping[pixel]
        object_pixels = sum(a!=b for a,b in zip(terrain,expected))
        ground = bytes(expected)
        segments = 0
        for channel in range(7,-1,-1):
            p = heads[channel]
            for _ in range(64):
                pos, ctl = self.word(p), self.word(p+8)
                yy, end = (pos>>8)|((ctl&4)<<6), (ctl>>8)|((ctl&2)<<7)
                if end <= yy:
                    break
                assert not ctl & 128
                self.draw(expected,p+16,0,((pos&255)<<1)+(ctl&1)-128,yy-65,end-yy,self.hlut[channel*16:channel*16+16])
                p += (end-yy+1)*16
                segments += 1
        for even,odd,xx,yy,rows in pairs:
            if rows:
                self.draw(expected,even,odd,xx,yy,rows,self.clut)
        u.mem_write(0x371200, struct.pack('>8I', *heads))
        u.mem_write(0x371240, b''.join(struct.pack('>IIiii', *p) for p in pairs))
        u.mem_write(0x372000,b''.join(object_states))
        pointers = [base+0x8494,trig_ptr,texture_ptr,source,self.dst,0x371000,0x371200,0x371100,0x371240,0x371180,len(object_states),0x372000]
        u.mem_write(self.config,struct.pack('>12I',*pointers))
        guard = b'\xa5'*256
        u.mem_write(self.dst-256,guard+bytes(64000)+guard)
        preserved = [UC_M68K_REG_D2,UC_M68K_REG_D3,UC_M68K_REG_D4,UC_M68K_REG_D5,UC_M68K_REG_D6,UC_M68K_REG_D7,UC_M68K_REG_A2,UC_M68K_REG_A3,UC_M68K_REG_A4,UC_M68K_REG_A5,UC_M68K_REG_A6]
        values = [u.reg_read(r) for r in preserved]
        u.reg_write(UC_M68K_REG_A0,self.config)
        u.reg_write(UC_M68K_REG_A7,self.stack)
        u.mem_write(self.stack,struct.pack('>I',0x300000))
        u.emu_start(self.entry,0x300000,count=3000000)
        assert u.reg_read(UC_M68K_REG_PC)==0x300000, hex(u.reg_read(UC_M68K_REG_PC))
        assert [u.reg_read(r) for r in preserved] == values
        assert u.reg_read(UC_M68K_REG_A7)==self.stack+4
        actual = bytes(u.mem_read(self.dst,64000))
        assert actual == expected, (tick,next((i,a,b) for i,(a,b) in enumerate(zip(actual,expected)) if a!=b))
        assert bytes(u.mem_read(self.dst-256,256)) == guard
        assert bytes(u.mem_read(self.dst+64000,256)) == guard
        (self.out/f'frame-{tick:03}.chunky').write_bytes(actual)
        (self.out/f'frame-{tick:03}.ppm').write_bytes(b'P6\n320 200\n255\n'+b''.join(self.palette[v*3:v*3+3] for v in actual))
        asset_base, asset_end = 0x122f0, 0x2e430
        assets = bytes(u.mem_read(asset_base, asset_end-asset_base))
        assert all(asset_base <= p < asset_end for p in heads)
        relative_pairs = []
        for even, odd, xx, yy, rows in pairs:
            if rows:
                assert asset_base <= even < asset_end and asset_base <= odd < asset_end
                relative_pairs.append((even-asset_base, odd-asset_base, xx, yy, rows))
            else:
                relative_pairs.append((0,0,0,0,0))
        record = (struct.pack('>5i', *camera)+raw+assets+struct.pack('>8I', *(p-asset_base for p in heads))
                  +b''.join(struct.pack('>IIiii', *p) for p in relative_pairs))
        packed_objects = bytearray()
        for state in object_states:
            src = struct.unpack_from('>I',state)[0]
            sw,sh = struct.unpack_from('>II',state,64)
            pixels = bytes(u.mem_read(src,sw*sh))
            if src not in self.object_images:
                self.object_images[src] = (len(self.object_pool),pixels)
                self.object_pool.extend(pixels)
            offset,previous = self.object_images[src]
            assert pixels==previous, 'Animated object source needs per-frame storage'
            packed_objects += struct.pack('>I',offset)+state[4:]
        objects_offset = len(record)
        record += struct.pack('>I',len(object_states))+packed_objects+bytes((32-len(object_states))*84)
        (self.R/'build/race-object-images.bin').write_bytes(self.object_pool or bytes(4))
        self.records.append(record)
        (self.R/'build/race-records.bin').write_bytes(b''.join(self.records))
        for name, data in [('texture',texture),('trig',bytes(u.mem_read(trig_ptr,0x4000))),('track-lut',self.mapping)]:
            path = self.R/f'build/race-{name}.bin'
            if len(self.records)>1:
                assert path.read_bytes()==data, 'Sequence changed shared resource: '+name
            else:
                path.write_bytes(data)
        (self.R/'build/race-layout.i').write_text(
            f'RACE_COUNT equ {len(self.records)}\nRACE_STRIDE equ {len(record)}\n'
            f'RACE_ASSETS equ 25620\nRACE_HEADS equ {25620+len(assets)}\n'
            f'RACE_PAIRS equ {25652+len(assets)}\nRACE_OBJECTS equ {objects_offset}\n')
        self.results.append(dict(tick=tick,camera=camera,hud_segments=segments,cockpit_pairs=sum(p[4]>0 for p in pairs),object_calls=len(object_states),object_pixels=object_pixels,sprite_pixels=sum(a!=b for a,b in zip(ground,actual)),sha256=hashlib.sha256(actual).hexdigest()))
        (self.out/'report.json').write_text(json.dumps(dict(frames=self.results,pixel_oracle='exact',guards='unchanged',registers='preserved',scope='Live replay physics -> 1x1 ground/scaled objects + doubled clean sky + evolving HUD/cockpit; no native timing test'),indent=2)+'\n')
