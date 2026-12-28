"""Sola shot inspector. Live GLSL preview runs on the same renderer as the master."""
import sys,subprocess,time,os
from pathlib import Path
from render import Studio
from settings import *
import tkinter as tk
from tkinter import ttk, filedialog,messagebox,simpledialog
from PIL import Image,ImageTk

BG='#0b0e19'; PANEL='#151a2b'; SOFT='#9da8c5'; FG='#edf1ff'; BLUE='#a7c4ff'
FONT='Microsoft YaHei UI'
def stamp(n):return f'{n//3600:02d}:{n//60%60:02d}.{n%60:02d}'
def short(s):return f'{s:.2f}'

class Editor:
    def __init__(self,win,h=450):
        self.win=win
        self.win.title('sola   /   BGA 动画工程')
        self.win.configure(bg=BG)
        self.win.resizable(False,False)
        self.studio=Studio(h)
        self.f=5400
        self.syncing=False
        self.dirty=False
        self.isplaying=False
        self.process=None
        self.job=None
        self.win.protocol('WM_DELETE_WINDOW',self.close)
        def frame(parent,**options):
            return tk.Frame(parent,bg=options.pop('bg',BG),**options)
        def label(parent,text,sz=10,ink=FG,**kw):
            return tk.Label(parent,text=text,fg=ink,bg=parent.cget('bg'),font=(FONT,sz),**kw)
        def button(parent,text,fun,bright=False):
            return tk.Button(parent,text=text,command=fun,relief='flat',bd=0,fg=BG if bright else FG,
               bg=BLUE if bright else '#28324c',cursor='hand2',activebackground='#d3ddff',activeforeground=BG,
               font=(FONT,10,'bold'),padx=13,pady=6)
        bar=frame(win)
        bar.pack(fill='x',padx=20,pady=(14,10))
        tk.Label(bar,text='s o l a',bg=BG,fg=FG,font=('Georgia',21,'bold')).pack(side='left')
        label(bar,'    /    BGA   ·   镜头预览',11,SOFT).pack(side='left')
        label(bar,'3840 × 2160     /     60 FPS     /     02:26.02',10,SOFT).pack(side='right')
        body=frame(win)
        body.pack(padx=20)
        view=frame(body)
        view.pack(side='left',anchor='n')
        self.img=tk.Label(view,borderwidth=0,highlightthickness=0,bg='black')
        self.img.pack()
        ctrl=frame(view)
        ctrl.pack(fill='x',pady=(10,6))
        self.play=button(ctrl,'▶  预览',self.toggle,True)
        self.play.pack(side='left')
        button(ctrl,'− 1 帧',lambda:self.seek(self.f-1)).pack(side='left',padx=(8,4))
        button(ctrl,'+ 1 帧',lambda:self.seek(self.f+1)).pack(side='left')
        button(ctrl,'跳转',self.jump).pack(side='left',padx=6)
        button(ctrl,'导出单帧',self.still).pack(side='left')
        self.time=label(ctrl,'',10,BLUE)
        self.time.pack(side='right')
        self.line=tk.Canvas(view,width=self.studio.w,height=41,bg=BG,bd=0,highlightthickness=0,cursor='hand2')
        self.line.pack()
        for action in ('<Button-1>','<B1-Motion>'):
            self.line.bind(action,lambda e:self.seek(round(8761*e.x/self.studio.w)))
        sidebar=frame(body,bg=PANEL,padx=14,pady=12)
        sidebar.pack(side='left',padx=(16,0),anchor='n',fill='y')
        label(sidebar,'镜头参数',11,BLUE).pack(anchor='w')
        self.combo=ttk.Combobox(sidebar,state='readonly',width=28,font=(FONT,10),
           values=[f'{i+1:02d}   {name}' for i,(_,name) in enumerate(CUTS)])
        self.combo.pack(fill='x',pady=(7,12))
        self.combo.bind('<<ComboboxSelected>>',lambda e:self.seek(CUTS[self.combo.current()][0]))
        self.sliders={}
        for key,labeltext in [('bloom','辉光'),('rings','盘亮度'),('angle','盘角度°'),('radius','盘半径'),('particles','粒亮度'),('size','粒大小'),('spread','粒分布'),('red','红'),('green','绿'),('blue','蓝')]:
            row=frame(sidebar,bg=PANEL)
            row.pack(fill='x',pady=1)
            label(row,labeltext,width=7,anchor='w').pack(side='left')
            val=label(row,'1.00',ink=BLUE,width=6)
            val.pack(side='right')
            v=tk.DoubleVar(value=1.)
            lo,hi,step=(-180,180,1) if key=='angle' else ((.25,2,.01) if key in ('size','radius','spread') else (0,2,.01))
            sc=tk.Scale(row,variable=v,from_=lo,to=hi,resolution=step,showvalue=False,
                    length=148,orient='horizontal',bg=PANEL,troughcolor='#394568',highlightthickness=0,bd=0,
                    sliderlength=11,width=13,activebackground=BLUE)
            sc.pack(side='left',pady=3)
            self.sliders[key]=(v,val)
            v.trace_add('write',lambda *args,k=key:self.adjust(k))
        label(sidebar,'参数仅作用于当前镜头',9,SOFT).pack(anchor='w',pady=(8,10))
        controls=frame(sidebar,bg=PANEL)
        controls.pack(fill='x')
        button(controls,'重置本段',self.reset).pack(side='left')
        button(controls,'保存参数',self.save,True).pack(side='right')
        footer=frame(sidebar,bg=PANEL)
        footer.pack(side='bottom',fill='x',pady=(14,0))
        button(footer,'导出本段',lambda:self.export(False)).pack(side='left')
        button(footer,'导出全片',lambda:self.export(True)).pack(side='right')
        mode='已找到本地音轨' if Path(__file__).with_name('sola.m4a').is_file() else '静音导出'
        self.status=label(win,f'静音预览    ·    {mode}    ·    空格播放或暂停    ·    ← → 逐帧',9,SOFT)
        self.status.pack(anchor='w',padx=20,pady=(9,16))
        win.bind('<Left>',lambda e:self.seek(self.f-1))
        win.bind('<Right>',lambda e:self.seek(self.f+1))
        win.bind('<space>',lambda e:self.toggle())
        self.show()
    def report(self,s):self.status.config(text=s)
    def sync(self):
        i=shot_index(self.f)
        self.syncing=True
        self.combo.current(i)
        self.key=str(CUTS[i][0])
        for key,(v,l) in self.sliders.items():
            value=self.studio.settings[self.key][key]
            v.set(value)
            l.config(text=short(value))
        self.syncing=False
    def adjust(self,key):
        if self.syncing:return
        v,l=self.sliders[key]
        l.config(text=short(v.get()))
        self.studio.settings[self.key][key]=v.get()
        self.dirty=True
        self.report('参数已修改    ·    保存后写入 look.json')
        if self.job is None:self.job=self.win.after_idle(self.show)
    def reset(self):
        self.studio.settings[self.key]=DEFAULTS.copy()
        self.dirty=True
        self.show()
        self.report('本段已恢复默认参数    ·    保存后生效')
    def save(self):
        save_settings(self.studio.settings)
        self.dirty=False
        self.report('已保存  ·  look.json')
    def show(self):
        self.job=None
        self.sync()
        w,h=self.studio.w,self.studio.h
        self.photo=ImageTk.PhotoImage(Image.frombytes('RGBA',(w,h),self.studio.render(self.f)))
        self.img.configure(image=self.photo)
        self.time.config(text=f'{stamp(self.f)}    /    {self.f:04d} 帧')
        self.line.delete('all')
        for i,(n,_) in enumerate(CUTS):
            self.line.create_rectangle(w*n/8762,9,w*shot_end(i)/8762-1,30,
                 fill='#7396de' if i==shot_index(self.f) else '#303b57',outline='')
        x=self.f*w/8762
        self.line.create_line(x,3,x,36,fill='white',width=2)
    def seek(self,f):
        if self.isplaying:self.toggle()
        self.f=max(0,min(8761,f))
        self.show()
    def toggle(self):
        self.isplaying=not self.isplaying
        self.play.config(text='Ⅱ  暂停' if self.isplaying else '▶  预览')
        if self.isplaying:
            if self.f>=8761:self.f=0
            self.start=time.monotonic()-self.f/60.
            self.tick()
    def tick(self):
        if not self.isplaying:return
        self.f=min(8761,int((time.monotonic()-self.start)*60))
        self.show()
        if self.f==8761:self.toggle()
        else:self.win.after(max(1,int(1000*(self.start+(self.f+1)/60-time.monotonic()))),self.tick)
    def jump(self):
        if self.isplaying:self.toggle()
        n=simpledialog.askinteger('跳转','目标帧号（0 至 8761）',parent=self.win,minvalue=0,maxvalue=8761,initialvalue=self.f)
        if n is not None:self.seek(n)
    def still(self):
        if self.isplaying:self.toggle()
        filename=filedialog.asksaveasfilename(defaultextension='.png',filetypes=[('PNG','*.png')],initialfile=f'sola-{self.f:04d}.png')
        if not filename:return
        if self.process is not None:
            self.report('请等待当前导出完成')
            return
        self.save()
        self.report('正在渲染单帧…')
        self.win.update_idletasks()
        try:
            import tempfile,shutil
            with tempfile.TemporaryDirectory() as d:
                args=[sys.executable,str(Path(__file__).with_name('render.py')),'--frames',str(self.f),'--out',d]
                subprocess.run(args,creationflags=subprocess.CREATE_NO_WINDOW,check=True)
                shutil.copyfile(Path(d)/f'{self.f:04d}.png',filename)
            self.report('已导出 3840 × 2160    ·    '+filename)
        except (OSError,subprocess.CalledProcessError) as exc:
            self.report('单帧导出失败    ·    '+str(exc))
    def export(self,allshots):
        if self.process is not None:
            self.report('正在导出，请等待当前任务完成')
            return
        if self.isplaying:self.toggle()
        file=filedialog.asksaveasfilename(defaultextension='.mp4',filetypes=[('MP4','*.mp4')],initialfile='sola-60-edit.mp4')
        if not file:return
        self.save()
        args=[sys.executable,str(Path(__file__).with_name('render.py')),'--out',file]
        if not allshots:args+=['--start',self.key,'--end',str(shot_end(shot_index(self.f)))]
        self.log=open(Path(__file__).with_name('export.log'),'w',encoding='utf-8')
        self.process=subprocess.Popen(args,stdout=self.log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
        self.file=file
        self.monitor()
    def monitor(self):
        if self.process.poll() is None:
            self.report('正在导出 4K    ·    '+self.file)
            self.win.after(1200,self.monitor)
        else:
            self.log.close()
            self.report('已导出    ·    '+self.file if self.process.returncode==0 else '导出失败，请检查 export.log')
            self.process=None
    def close(self):
        if self.dirty:
            choice=messagebox.askyesnocancel('sola','保存当前镜头参数？')
            if choice is None:return
            if choice:self.save()
        self.win.destroy()
if __name__=='__main__':
    win=tk.Tk()
    if '--test' in sys.argv:win.withdraw()
    ed=Editor(win,450 if win.winfo_screenheight()>770 else 378)
    if '--test' in sys.argv:
        for i,(f,name) in enumerate(CUTS):
            ed.seek(f)
            assert ed.combo.current()==i
        ed.sliders['red'][0].set(.74)
        win.update()
        assert ed.studio.settings[ed.key]['red']==.74
        ed.reset()
        ed.seek(5400)
        before=ed.studio.render(5400)
        ed.sliders['angle'][0].set(17)
        ed.sliders['spread'][0].set(1.3)
        win.update()
        assert ed.studio.render(5400)!=before
        ed.reset()
        win.update()
        assert ed.studio.render(5400)==before
        print('preview OK',win.winfo_reqwidth(),win.winfo_reqheight())
        win.destroy()
    else:win.mainloop()
