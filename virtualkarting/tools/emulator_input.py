"""Inject test input only into the isolated emulator Xvfb display :99."""
import ctypes as C, sys, time
x = C.CDLL('libX11.so.6'); t = C.CDLL('libXtst.so.6')
x.XOpenDisplay.argtypes=[C.c_char_p];x.XOpenDisplay.restype=C.c_void_p
x.XFlush.argtypes=[C.c_void_p];x.XCloseDisplay.argtypes=[C.c_void_p]
x.XStringToKeysym.argtypes=[C.c_char_p];x.XStringToKeysym.restype=C.c_ulong
x.XKeysymToKeycode.argtypes=[C.c_void_p,C.c_ulong];x.XKeysymToKeycode.restype=C.c_uint
for name, args in [('XTestFakeMotionEvent',[C.c_void_p,C.c_int,C.c_int,C.c_int,C.c_ulong]),('XTestFakeRelativeMotionEvent',[C.c_void_p,C.c_int,C.c_int,C.c_ulong]),('XTestFakeButtonEvent',[C.c_void_p,C.c_uint,C.c_int,C.c_ulong]),('XTestFakeKeyEvent',[C.c_void_p,C.c_uint,C.c_int,C.c_ulong])]:getattr(t,name).argtypes=args
d=x.XOpenDisplay(b':99');assert d, 'Isolated display :99 is not running'
try:
    command=sys.argv[1]
    if command=='focus':
        x.XSetInputFocus.argtypes=[C.c_void_p,C.c_ulong,C.c_int,C.c_ulong]
        x.XSetInputFocus(d,int(sys.argv[2],0),1,0)
    elif command=='move':t.XTestFakeMotionEvent(d,-1,int(sys.argv[2]),int(sys.argv[3]),0)
    elif command=='relative':t.XTestFakeRelativeMotionEvent(d,int(sys.argv[2]),int(sys.argv[3]),0)
    elif command=='chord':
        codes=[x.XKeysymToKeycode(d,x.XStringToKeysym(k.encode())) for k in sys.argv[2:]]
        for code in codes:t.XTestFakeKeyEvent(d,code,1,0)
        x.XFlush(d);time.sleep(0.15)
        for code in reversed(codes):t.XTestFakeKeyEvent(d,code,0,0)
    elif command in ['down','up']:
        code=x.XKeysymToKeycode(d,x.XStringToKeysym(sys.argv[2].encode()))
        t.XTestFakeKeyEvent(d,code,command=='down',0)
    elif command in ['click','key']:
        code=int(sys.argv[2]) if command=='click' else x.XKeysymToKeycode(d,x.XStringToKeysym(sys.argv[2].encode()))
        fn=t.XTestFakeButtonEvent if command=='click' else t.XTestFakeKeyEvent
        fn(d,code,1,0);x.XFlush(d);time.sleep(0.15);fn(d,code,0,0)
    else:raise ValueError(command)
    x.XFlush(d)
finally:x.XCloseDisplay(d)
