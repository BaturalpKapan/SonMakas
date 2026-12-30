"""Capture the Unreal Editor window (PrintWindow) to a PNG. Usage: capture_window.py out.png [title_substring]"""
import ctypes, ctypes.wintypes as wt, sys
from PIL import Image
u32=ctypes.windll.user32; g32=ctypes.windll.gdi32
u32.SetProcessDPIAware()
out=sys.argv[1]; want=sys.argv[2] if len(sys.argv)>2 else ''
wins=[]
@ctypes.WINFUNCTYPE(ctypes.c_bool, wt.HWND, wt.LPARAM)
def cb(h,l):
    if u32.IsWindowVisible(h):
        n=u32.GetWindowTextLengthW(h); b=ctypes.create_unicode_buffer(n+1); u32.GetWindowTextW(h,b,n+1)
        r=wt.RECT(); u32.GetWindowRect(h,ctypes.byref(r))
        wins.append((h,b.value,r.right-r.left,r.bottom-r.top))
    return True
u32.EnumWindows(cb,0)
cands=[w for w in wins if want and want in w[1]] or [w for w in wins if 'Unreal Editor' in w[1] or 'SonMakas' in w[1]]
for w in wins:
    if 'Unreal' in w[1] or 'SonMakas' in w[1] or 'Kovuldun' in w[1]: print('WIN', w)
h,title,W,H=max(cands,key=lambda w:w[2]*w[3])
print('USING', title, W, H)
hdc=u32.GetWindowDC(h); mdc=g32.CreateCompatibleDC(hdc); bmp=g32.CreateCompatibleBitmap(hdc,W,H); g32.SelectObject(mdc,bmp)
u32.PrintWindow(h,mdc,2)
class BIH(ctypes.Structure): _fields_=[('biSize',wt.DWORD),('biWidth',ctypes.c_long),('biHeight',ctypes.c_long),('biPlanes',wt.WORD),('biBitCount',wt.WORD),('biCompression',wt.DWORD),('biSizeImage',wt.DWORD),('a',ctypes.c_long),('b',ctypes.c_long),('c',wt.DWORD),('d',wt.DWORD)]
bi=BIH(ctypes.sizeof(BIH),W,-H,1,32,0,0,0,0,0,0); buf=ctypes.create_string_buffer(W*H*4)
g32.GetDIBits(mdc,bmp,0,H,buf,ctypes.byref(bi),0)
Image.frombuffer('RGB',(W,H),buf,'raw','BGRX',0,1).save(out)
g32.DeleteObject(bmp); g32.DeleteDC(mdc); u32.ReleaseDC(h,hdc); print('SAVED',out)
