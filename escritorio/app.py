"""Livi / Balanceo de Créditos — interfaz de escritorio."""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from dataclasses import replace, fields
from uuid import uuid4
from threading import Thread, Event
from queue import Queue, Empty
from escritorio.motor import *

NAVY="#12243d"; BLUE="#225da8"; GOLD="#f4bf35"; BG="#edf2f8"; INK="#172c45"

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Livi / Balanceo de Créditos")
        self.geometry("1160x800"); self.minsize(880,650); self.configure(bg=BG)
        self.curso=ejemplo(); self.propuesta=None; self.job=None; self.cancelar=Event()
        self.protocol("WM_DELETE_WINDOW",self.cerrar)
        sty=ttk.Style(self); sty.theme_use("clam")
        sty.configure("TFrame",background=BG); sty.configure("TLabel",background=BG,foreground=INK,font=("Segoe UI",10))
        sty.configure("TButton",font=("Segoe UI",10),padding=8)
        sty.configure("Accent.TButton",background=BLUE,foreground="white")
        sty.map("Accent.TButton",background=[("active","#174a8c")])
        sty.configure("Treeview",rowheight=28,font=("Segoe UI",10),background="white",fieldbackground="white",foreground=INK)
        sty.configure("Treeview.Heading",font=("Segoe UI",10,"bold"),background="#dbe7f6",foreground=NAVY)
        sty.configure("TNotebook",background=BG); sty.configure("TNotebook.Tab",padding=(18,10))
        header=tk.Frame(self,bg=NAVY,padx=24,pady=18); header.pack(fill="x")
        tk.Label(header,text="Livi /",bg=NAVY,fg=GOLD,font=("Segoe UI",20,"bold")).pack(side="left")
        tk.Label(header,text="  Balanceo de Créditos",bg=NAVY,fg="white",font=("Segoe UI",20,"bold")).pack(side="left")
        tk.Label(header,text="SIMULACIÓN EDUCATIVA  ·  OFFLINE",bg=NAVY,fg="#bbcce4",font=("Segoe UI",10)).pack(side="right")
        bar=ttk.Frame(self,padding=12); bar.pack(fill="x")
        self.nombre=tk.StringVar()
        ttk.Label(bar,text="Asignatura").pack(side="left")
        ttk.Entry(bar,textvariable=self.nombre,width=34).pack(side="left",padx=8)
        for label,fn in [("Nuevo",self.nuevo),("Ejemplo",self.ejemplo),("Abrir",self.abrir),("Guardar",self.guardar)]:
            ttk.Button(bar,text=label,command=fn).pack(side="left",padx=3)
        self.nb=ttk.Notebook(self); self.nb.pack(fill="both",expand=True,padx=14,pady=(0,8))
        self.act=ttk.Frame(self.nb,padding=10); self.per=ttk.Frame(self.nb,padding=10); self.res=ttk.Frame(self.nb,padding=10)
        for f,t in [(self.act,"Actividades"),(self.per,"Perfiles"),(self.res,"Resultados y optimización")]:self.nb.add(f,text=t)
        self.at=self.tabla(self.act,["Actividad","Categoría","Horas","Peso","Mín.","Máx.","Créditos","Saciedad"],[230,130,70,70,70,70,80,80])
        self.pt=self.tabla(self.per,["Perfil","Sensibilidad α","Aversión β","Saciedad γ","Horas disponibles"],[230,130,130,130,140])
        for frame,kind in [(self.act,"a"),(self.per,"p")]:
            botones=ttk.Frame(frame); botones.pack(fill="x",before=frame.winfo_children()[0])
            for label,fn in [("Añadir",lambda k=kind:self.editar(k,False)),("Editar",lambda k=kind:self.editar(k,True)),("Eliminar",lambda k=kind:self.eliminar(k))]:
                ttk.Button(botones,text=label,command=fn).pack(side="left",padx=(0,6),pady=5)
        controls=ttk.Frame(self.res); controls.pack(fill="x")
        self.obj=tk.StringVar(value="Valor educativo"); self.it=tk.StringVar(value="1000"); self.seed=tk.StringVar(value="42")
        ttk.Button(controls,text="Simular",style="Accent.TButton",command=self.simular).pack(side="left",padx=3)
        ttk.Combobox(controls,textvariable=self.obj,values=["Valor educativo","Equidad","Participación"],state="readonly",width=18).pack(side="left",padx=3)
        for label,var in [("Iteraciones",self.it),("Semilla",self.seed)]:
            ttk.Label(controls,text=label).pack(side="left",padx=3); ttk.Entry(controls,textvariable=var,width=7).pack(side="left")
        ttk.Button(controls,text="Optimizar",style="Accent.TButton",command=self.optimizar).pack(side="left",padx=3)
        ttk.Button(controls,text="Cancelar",command=self.cancelar.set).pack(side="left",padx=3)
        self.kpi=ttk.Label(self.res,text="",font=("Segoe UI",13,"bold")); self.kpi.pack(fill="x",pady=10)
        self.chart=tk.Canvas(self.res,height=100,bg=BG,highlightthickness=0); self.chart.pack(fill="x")
        self.rt=self.tabla(self.res,["Perfil","Horas","Créditos","Valor","Actividades","Selección"],[150,70,75,65,80,450],height=5)
        self.ct=self.tabla(self.res,["Actividad","Actual","Propuesta"],[360,110,110],height=5)
        actions=ttk.Frame(self.res); actions.pack(fill="x",pady=5)
        ttk.Button(actions,text="Aplicar propuesta",command=self.aplicar).pack(side="left",padx=3)
        ttk.Button(actions,text="Exportar CSV",command=self.exportar).pack(side="left",padx=3)
        self.status=tk.StringVar(value="Listo")
        ttk.Label(self,textvariable=self.status,padding=(15,5)).pack(fill="x")
        self.refresh()
    def tabla(self,parent,columns,widths,height=10):
        frame=ttk.Frame(parent); frame.pack(fill="both",expand=True,pady=4)
        t=ttk.Treeview(frame,columns=columns,show="headings",height=height,selectmode="browse")
        v=ttk.Scrollbar(frame,orient="vertical",command=t.yview); h=ttk.Scrollbar(frame,orient="horizontal",command=t.xview)
        t.configure(yscrollcommand=v.set,xscrollcommand=h.set)
        t.grid(row=0,column=0,sticky="nsew"); v.grid(row=0,column=1,sticky="ns"); h.grid(row=1,column=0,sticky="ew")
        frame.rowconfigure(0,weight=1); frame.columnconfigure(0,weight=1)
        for c,w in zip(columns,widths):t.heading(c,text=c); t.column(c,width=w,minwidth=55)
        return t
    def libre(self):
        if self.job: messagebox.showinfo("Optimización","Espera o cancela la búsqueda."); return False
        return True
    def actual(self):
        return validar(replace(self.curso,nombre=self.nombre.get()))
    def refresh(self):
        self.nombre.set(self.curso.nombre); self.propuesta=None
        for t in (self.at,self.pt,self.rt,self.ct):t.delete(*t.get_children())
        self.chart.delete("all"); self.kpi.configure(text="Ejecuta una simulación para comparar escenarios.")
        for a in self.curso.actividades:self.at.insert("","end",iid=a.id,values=(a.nombre,a.categoria,a.horas,a.peso,a.minimo,a.maximo,a.creditos,"Sí" if a.saciedad else "No"))
        for i,p in enumerate(self.curso.perfiles):self.pt.insert("","end",iid=str(i),values=(p.nombre,p.alpha,p.beta,p.gamma,p.tiempo))
    def error(self,e):messagebox.showerror("Revisar datos",str(e))
    def nuevo(self):
        if self.libre():
            self.curso=Curso("Nueva asignatura",(Actividad("a1","Actividad 1","General",1,1,0,100,20),),(Perfil("Perfil 1",1,1,1,10),)); self.refresh()
    def ejemplo(self):
        if self.libre(): self.curso=ejemplo(); self.refresh()
    def abrir(self):
        if not self.libre():return
        ruta=filedialog.askopenfilename(filetypes=[("Escenario JSON","*.json")])
        if ruta:
            try:self.curso=cargar(ruta); self.refresh()
            except Exception as e:self.error(e)
    def guardar(self):
        ruta=filedialog.asksaveasfilename(defaultextension=".json",filetypes=[("Escenario JSON","*.json")])
        if ruta:
            try:guardar(self.actual(),ruta); self.status.set("Escenario guardado.")
            except Exception as e:self.error(e)
    def editar(self,k,editar):
        if not self.libre():return
        t=self.at if k=="a" else self.pt; sel=t.selection()
        lista=list(self.curso.actividades if k=="a" else self.curso.perfiles)
        if editar and not sel:return
        idx=next((i for i,a in enumerate(lista) if a.id==sel[0]),None) if editar and k=="a" else int(sel[0]) if editar else None
        old=lista[idx] if editar else Actividad(uuid4().hex,"","General",1,1,0,100,20) if k=="a" else Perfil("",1,1,1,10)
        win=tk.Toplevel(self); win.title("Editar datos"); win.transient(self); win.grab_set()
        box=ttk.Frame(win,padding=20); box.pack(fill="both",expand=True); variables={}
        for i,f in enumerate(fields(old)):
            if f.name=="id":continue
            value=getattr(old,f.name); var=tk.BooleanVar(value=value) if type(value) is bool else tk.StringVar(value=str(value))
            variables[f.name]=(var, bool if f.name=="saciedad" else float if f.name in {"horas","peso","alpha","beta","gamma","tiempo"} else int if f.name in {"minimo","maximo","creditos"} else str)
            ttk.Label(box,text=f.name.capitalize()).grid(row=i,column=0,sticky="w",pady=5)
            (ttk.Checkbutton(box,variable=var) if type(value) is bool else ttk.Entry(box,textvariable=var,width=32)).grid(row=i,column=1,sticky="ew",padx=8)
        def aceptar():
            try:
                nuevo=replace(old,**{n:typ(v.get()) for n,(v,typ) in variables.items()})
                nueva_lista=lista.copy()
                if editar:nueva_lista[idx]=nuevo
                else:nueva_lista.append(nuevo)
                candidato=replace(self.curso,nombre=self.nombre.get(),**{"actividades" if k=="a" else "perfiles":tuple(nueva_lista)})
                self.curso=validar(candidato); self.refresh(); win.destroy()
            except Exception as e:self.error(e)
        ttk.Button(box,text="Guardar",style="Accent.TButton",command=aceptar).grid(row=20,column=1,sticky="e")
    def eliminar(self,k):
        if not self.libre():return
        t=self.at if k=="a" else self.pt; sel=t.selection()
        if not sel:return
        try:
            lista=tuple(a for a in self.curso.actividades if a.id!=sel[0]) if k=="a" else tuple(p for i,p in enumerate(self.curso.perfiles) if i!=int(sel[0]))
            self.curso=validar(replace(self.curso,nombre=self.nombre.get(),**{"actividades" if k=="a" else "perfiles":lista})); self.refresh()
        except Exception as e:self.error(e)
    def mostrar(self,creditos,r):
        base=evaluar(self.actual())
        self.kpi.configure(text=f"Valor educativo: {base['valor']:.2f} → {r['valor']:.2f}    |    Actividades: {base['actividades']} → {r['actividades']}    |    Gini: {base['gini']:.3f} → {r['gini']:.3f}")
        self.update_idletasks()
        self.chart.delete("all")
        maxv=max(1,base["valor"],r["valor"]); width=max(300,self.chart.winfo_width()-180)
        for y,label,val,color in [(18,"Actual",base["valor"],BLUE),(55,"Evaluado",r["valor"],GOLD)]:
            self.chart.create_text(12,y+12,text=label,anchor="w",fill=INK); self.chart.create_rectangle(115,y,115+width*val/maxv,y+24,fill=color,outline=""); self.chart.create_text(120+width*val/maxv,y+12,text=f"{val:.2f}",anchor="w",fill=INK)
        for t in (self.rt,self.ct):t.delete(*t.get_children())
        nombres={a.id:a.nombre for a in self.curso.actividades}
        for p in r["perfiles"]:self.rt.insert("","end",values=(p["perfil"],round(p["horas"],2),p["creditos"],round(p["valor"],2),p["actividades"],", ".join(nombres[x] for x in p["seleccion"])))
        for a in self.curso.actividades:self.ct.insert("","end",values=(a.nombre,a.creditos,creditos[a.id]))
        self.status.set("Resultados simulados; no predicen calificaciones reales.")
    def simular(self):
        if not self.libre():return
        try:
            c=self.actual(); vals={a.id:a.creditos for a in c.actividades}; self.propuesta=None; self.mostrar(vals,evaluar(c))
        except Exception as e:self.error(e)
    def optimizar(self):
        if not self.libre():return
        try:c=self.actual(); n=int(self.it.get()); seed=int(self.seed.get()); obj=self.obj.get()
        except Exception as e:self.error(e);return
        self.cancelar.clear(); q=Queue(); self.job=q
        def worker():
            try:q.put(("fin",optimizar(c,n,seed,obj,self.cancelar.is_set,lambda i:q.put(("progreso",i)))))
            except Exception as e:q.put(("error",e))
        Thread(target=worker,daemon=True).start()
        def poll():
            try:
                while True:
                    tipo,val=q.get_nowait()
                    if tipo=="progreso":self.status.set(f"Buscando: {val}/{n}");continue
                    self.job=None
                    if tipo=="error":self.error(val)
                    elif val is None:self.status.set("Búsqueda cancelada.")
                    else:
                        try:self.propuesta=val[0];self.mostrar(*val)
                        except Exception as e:self.error(e)
                    return
            except Empty:self.after(80,poll)
        self.after(80,poll)
    def aplicar(self):
        if not self.libre() or self.propuesta is None:return
        self.curso=replace(self.actual(),actividades=tuple(replace(a,creditos=self.propuesta[a.id]) for a in self.curso.actividades)); self.refresh(); self.simular()
    def exportar(self):
        if not self.libre():return
        ruta=filedialog.asksaveasfilename(defaultextension=".csv",filetypes=[("CSV","*.csv")])
        if ruta:
            try:exportar(self.actual(),self.propuesta or {a.id:a.creditos for a in self.curso.actividades},ruta);self.status.set("CSV exportado.")
            except Exception as e:self.error(e)
    def cerrar(self):
        self.cancelar.set();self.destroy()

if __name__=="__main__":
    App().mainloop()
