"""Original-art pixel checks, bounded scrolling and native session transition tests."""
from pathlib import Path
import hashlib,json,struct
s=(Path(__file__).parent/'verify_resolution.py').read_text();exec(s[:s.index('reports=[]')])
reports=[]
for mode in ['AGA','RTG']:
    g=Game('VK-Intro-'+mode);u=g.u
    code=bytes(u.mem_read(0x10000,65536))
    api=struct.unpack_from('>17I',code,code.index(b'VKPT')+4)
    init,title,credits,update,drawtitle,drawcredits,row,elapsed,back,data,decoded,quitflag,h12,h14,palette,option,last=api
    jy=struct.unpack_from('>20I',code,code.index(b'VKJY')+4)
    mn=struct.unpack_from('>6I',code,code.index(b'VKMN')+4)
    def rd(a):return struct.unpack('>I',u.mem_read(a,4))[0]
    def key(k):u.mem_write(g.event,bytes([k]));g.call(g.render)
    records=bytes(u.mem_read(g.main+0x3668,72))
    prefs=tuple(rd(a) for a in [g.track,g.cls,mn[2],mn[3]])
    packed_before=bytes(u.mem_read(h14,23280))
    assert rd(g.phase)==8
    g.put(g.due,0);g.call(g.render)
    publisher=(R/'analysis/presentation-audit/publisher.chunky').read_bytes()
    assert g.pixels()==publisher,'OTM artwork must be exact'
    fmt='copper' if mode=='AGA' else 'rgb32'
    publisher_palette=(R/f'build/presentation-publisher.{fmt}').read_bytes()
    assert bytes(u.mem_read(rd(palette),len(publisher_palette)))==publisher_palette
    for chunks in [[1]*100,[8]*12+[4]]:
        g.call(init);g.put(g.due,0);g.call(g.render)
        for n in chunks[:-1]:g.put(g.due,n);g.call(g.render);assert rd(g.phase)==8
        g.put(g.due,chunks[-1]);g.call(g.render);assert rd(g.phase)==6
    for k in [0x44,0x40]:
        g.call(init);g.put(g.due,0);key(k);assert rd(g.phase)==6
    g.put(g.due,0);g.call(g.render)
    original=(R/'analysis/presentation-audit/title.chunky').read_bytes()
    remap=(R/'build/presentation-title-remap.bin').read_bytes()
    mapped=bytes(remap[x] for x in original)
    expected=bytearray(mapped)
    overlay=(R/'build/presentation-enhanced.bin').read_bytes()
    for y in range(25):
        for x in range(194):
            mask,index=overlay[(y*194+x)*2:(y*194+x)*2+2]
            if mask:expected[(157+y)*320+94+x]=index
    expected=bytes(expected)
    assert expected[:157*320]==mapped[:157*320] and expected[182*320:]==mapped[182*320:]
    assert g.pixels()==expected,'title pixels'
    fmt='copper' if mode=='AGA' else 'rgb32'
    pal=(R/f'build/presentation-title.{fmt}').read_bytes()
    assert bytes(u.mem_read(rd(palette),len(pal)))==pal
    for resolution in [1,0]:
        u.mem_write(g.res[0],bytes([resolution]));g.call(g.render);assert g.pixels()==expected
    # Timeout is expressed in simulation ticks, independent of presentation count.
    for chunks in [[1]*250,[8]*31+[2]]:
        g.call(init);key(0x44);g.put(g.due,0);g.call(g.render)
        for n in chunks[:-1]:g.put(g.due,n);g.call(g.render);assert rd(g.phase)==6
        g.put(g.due,chunks[-1]);g.call(g.render);assert rd(g.phase)==0
    # Title skip consumes the event (must not also launch a race).
    for event in [0x44,0x40,0x37]:
        g.call(init);key(0x44);g.put(g.due,0);key(event);assert rd(g.phase)==0 and u.mem_read(g.fly,1)==b'\0'
    # Ordinary Options path, including original-art title and credits actions.
    g.put(mn[0],3);key(0x44);assert rd(g.phase)==5
    g.put(option,3);key(0x44);assert rd(g.phase)==6 and g.pixels()==expected
    key(0x44);assert rd(g.phase)==5
    g.put(option,4);key(0x44);assert rd(g.phase)==7 and u.mem_read(decoded,1)!=b'\0'
    mono=(R/'analysis/presentation-audit/credits.mono').read_bytes()
    assert bytes(u.mem_read(data,len(mono)))==mono
    assert bytes(u.mem_read(h14,23280))==packed_before,'decoder must not change embedded input'
    pal=(R/f'build/presentation-credits.{fmt}').read_bytes()
    assert bytes(u.mem_read(rd(palette),len(pal)))==pal
    for y in [0,1,24,257,1000,1334]:
        g.put(row,y);g.put(last,-1);g.put(g.due,0);g.call(g.render)
        want=bytes((v>>bit)&1 for v in mono[y*40:(y+190)*40] for bit in range(7,-1,-1))
        assert g.pixels()[:60800]==want,(mode,y)
        assert set(g.pixels()[60800:])<={0,1}
    g.put(row,0);key(0x4c);assert rd(row)==0
    key(0x4d);assert rd(row)==24
    g.put(row,1330);key(0x4d);assert rd(row)==1334
    g.put(g.due,8);g.call(g.render);assert rd(row)==1334
    # Re-enter resets scroll and does not reuse a stale framebuffer.
    key(0x44);assert rd(g.phase)==5
    g.put(g.due,0);key(0x44);assert rd(g.phase)==7 and rd(row)==0
    for chunks in [[1]*30,[8,8,8,6]]:
        g.put(row,0);g.put(elapsed,0)
        for n in chunks:g.put(g.due,n);g.call(g.render)
        assert rd(row)==10
    g.put(g.due,0);key(0x37);assert rd(g.phase)==0
    assert tuple(rd(a) for a in [g.track,g.cls,mn[2],mn[3]])==prefs
    assert bytes(u.mem_read(g.main+0x3668,72))==records
    # Quit action must only request the same outer-loop cleanup as Esc.
    g.put(mn[0],3);key(0x44);g.put(option,5)
    key(0x4e);assert u.mem_read(quitflag,1)==b'\0','arrows must not quit'
    key(0x44);assert u.mem_read(quitflag,1)!=b'\0'
    assert bytes(u.mem_read(g.main+0x3668,72))==records
    # Actual input handler still handles Esc in every presentation/menu phase.
    for phase in [0,5,6,7,8]:
        g.put(g.phase,phase);u.mem_write(quitflag,b'\0')
        u.mem_write(0xed0000,bytes(24));u.mem_write(0xed0004,b'\1');u.mem_write(0xed0006,b'\0\x45')
        u.reg_write(UC_M68K_REG_A0,0xed0000);u.reg_write(UC_M68K_REG_A1,jy[19]);g.call(jy[16])
        assert u.mem_read(quitflag,1)!=b'\0'
        u.mem_write(0xed0006,b'\0\xc5');u.reg_write(UC_M68K_REG_A0,0xed0000);u.reg_write(UC_M68K_REG_A1,jy[19]);g.call(jy[16])
    if mode=='AGA':
        toggle_begin,toggle_end,beam,tab=struct.unpack_from('>4I',code,code.index(b'VKTV')+4)
        def tabkey(k):
            u.mem_write(0xed0000,bytes(24));u.mem_write(0xed0004,b'\1');u.mem_write(0xed0006,struct.pack('>H',k))
            u.reg_write(UC_M68K_REG_A0,0xed0000);u.reg_write(UC_M68K_REG_A1,jy[19]);g.call(jy[16])
        def toggle():u.emu_start(toggle_begin,toggle_end,count=100)
        for phase in [8,6,7,0,1,2,3,4,5]:
            g.put(g.phase,phase);u.mem_write(tab,bytes(2));u.mem_write(beam,b'\0\x20')
            tabkey(0x42);toggle();assert bytes(u.mem_read(beam,2))==b'\0\0'
            tabkey(0x42);toggle();assert bytes(u.mem_read(beam,2))==b'\0\0' # Held key.
            tabkey(0xc2);tabkey(0x42);toggle();assert bytes(u.mem_read(beam,2))==b'\0\x20'
            assert u.mem_read(g.event,1)==b'\0','Tab must not leak into menus'
            tabkey(0xc2)
    reports.append(dict(backend=mode,sha256=hashlib.sha256((R/f'build/VK-Intro-{mode}').read_bytes()).hexdigest(),
        publisher_exact=True,publisher_then_title=True,aga_tab_all_phases=(mode=='AGA'),title_matches_approved_overlay=True,title_matches_authorized_palette_remap=True,
        credits_exact=True,palettes_exact=True,scroll_bounds=True,skip_back=True,
        timing_tick_based=True,preferences_records_unchanged=True,embedded_assets_immutable=True,
        quit_action=True,esc_all_phases=True,hardware='unmapped'))
    print(mode,'presentation PASS',flush=True)
(R/'analysis/intro-verification.json').write_text(json.dumps(reports,indent=2)+'\n')
