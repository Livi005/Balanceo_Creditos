"""Motor genérico offline. Sin dependencias externas."""
from dataclasses import dataclass, asdict
from pathlib import Path
import csv
import json
import math
import random

@dataclass(frozen=True)
class Actividad:
    id: str
    nombre: str
    categoria: str
    horas: float
    peso: float
    minimo: int
    maximo: int
    creditos: int
    saciedad: bool = False

@dataclass(frozen=True)
class Perfil:
    nombre: str
    alpha: float
    beta: float
    gamma: float
    tiempo: float

@dataclass(frozen=True)
class Curso:
    nombre: str
    actividades: tuple[Actividad, ...]
    perfiles: tuple[Perfil, ...]

def validar(curso):
    if not curso.nombre.strip() or not curso.actividades or not curso.perfiles:
        raise ValueError("Indique nombre, actividades y perfiles.")
    if len(curso.actividades)>200 or len(curso.perfiles)>30:
        raise ValueError("Máximo: 200 actividades y 30 perfiles.")
    ids=set()
    for a in curso.actividades:
        if not a.id.strip() or not a.nombre.strip() or not a.categoria.strip() or a.id in ids:
            raise ValueError("Actividades: identificadores únicos, nombre y categoría obligatorios.")
        ids.add(a.id)
        if not all(math.isfinite(v) for v in (a.horas,a.peso)) or a.horas<=0 or not 0<=a.peso<=1:
            raise ValueError(f"{a.nombre}: horas positivas y peso entre 0 y 1.")
        if not all(type(n) is int for n in (a.minimo,a.maximo,a.creditos)) or not 0<=a.minimo<=a.creditos<=a.maximo<=100000:
            raise ValueError(f"{a.nombre}: mínimo ≤ créditos ≤ máximo (enteros de 0 a 100000).")
        if type(a.saciedad) is not bool:
            raise ValueError("Saciedad debe ser verdadera o falsa.")
    nombres=set()
    for p in curso.perfiles:
        if not p.nombre.strip() or p.nombre in nombres:
            raise ValueError("Nombres de perfiles únicos y no vacíos.")
        nombres.add(p.nombre)
        if not all(math.isfinite(v) and v>=0 for v in (p.alpha,p.beta,p.gamma,p.tiempo)):
            raise ValueError("Parámetros de perfil finitos y no negativos.")
    return curso

def ejemplo():
    from src.activities import ACTIVIDADES
    from src.profiles import PERFILES
    ruta=Path(__file__).resolve().parents[1]/"data"/"mejor_distribucion.csv"
    with ruta.open(encoding="utf-8-sig",newline="") as f:
        valores={r["Actividad"]:int(r["Créditos Asignados"]) for r in csv.DictReader(f)}
    acts=[]
    for a in ACTIVIDADES:
        lo,hi={"Meme":(1,25),"Clase":(10,40)}.get(a.categoria,(20,100))
        acts.append(Actividad(a.id,a.nombre,a.categoria,a.esfuerzo,a.peso_educativo,lo,hi,valores[a.id],a.categoria=="Meme"))
    nombres={"Barco":"Tiempo limitado","Media":"Intermedio","Brillante":"Tiempo amplio"}
    return validar(Curso("Matemática Numérica",tuple(acts),tuple(Perfil(nombres.get(p.nombre,p.nombre),p.alpha,p.beta,p.gamma,p.tiempo_max) for p in PERFILES.values())))

def guardar(curso, ruta):
    validar(curso)
    Path(ruta).write_text(json.dumps({"version":1, **asdict(curso)},ensure_ascii=False,indent=2),encoding="utf-8")

def cargar(ruta):
    datos=json.loads(Path(ruta).read_text(encoding="utf-8-sig"))
    if datos.get("version")!=1:
        raise ValueError("Versión de escenario no compatible.")
    return validar(Curso(datos["nombre"],tuple(Actividad(**a) for a in datos["actividades"]),tuple(Perfil(**p) for p in datos["perfiles"])))

def utilidad(a,c,p,previas):
    return p.alpha*c/a.horas-p.beta*a.horas-(p.gamma*previas if a.saciedad else 0)

def simular(curso,p,creditos):
    disponibles=list(curso.actividades)
    seleccion=[]
    tiempo=0.0
    previas=0
    while disponibles:
        caben=[a for a in disponibles if tiempo+a.horas<=p.tiempo+1e-9]
        if not caben:
            break
        a=max(caben,key=lambda a:utilidad(a,creditos[a.id],p,previas))
        if utilidad(a,creditos[a.id],p,previas)<=0:
            break
        seleccion.append(a)
        disponibles.remove(a)
        tiempo+=a.horas
        previas+=a.saciedad
    return {"perfil":p.nombre,"seleccion":tuple(a.id for a in seleccion),"horas":tiempo,
            "creditos":sum(creditos[a.id] for a in seleccion),"valor":sum(a.peso for a in seleccion),
            "actividades":len(seleccion),"saciedad":previas,
            "categorias":{cat:sum(a.categoria==cat for a in seleccion) for cat in sorted({a.categoria for a in curso.actividades})}}

def gini(xs):
    xs=sorted(xs)
    total=sum(xs)
    return sum((2*i-len(xs)-1)*v for i,v in enumerate(xs,1))/(len(xs)*total) if total else 0.0

def evaluar(curso,creditos=None):
    validar(curso)
    if creditos is None:
        creditos={a.id:a.creditos for a in curso.actividades}
    if set(creditos)!={a.id for a in curso.actividades} or any(type(creditos[a.id]) is not int or not a.minimo<=creditos[a.id]<=a.maximo for a in curso.actividades):
        raise ValueError("Distribución fuera de límites.")
    filas=[simular(curso,p,creditos) for p in curso.perfiles]
    return {"perfiles":filas,"valor":sum(r["valor"] for r in filas),"creditos":sum(r["creditos"] for r in filas),
            "actividades":sum(r["actividades"] for r in filas),"saciedad":sum(r["saciedad"] for r in filas),
            "gini":gini([r["creditos"] for r in filas]),"min_valor":min(r["valor"] for r in filas)}

def puntuar(r,objetivo):
    if objetivo=="Equidad":
        return (r["min_valor"],-r["gini"],r["valor"],-r["saciedad"],-r["creditos"])
    if objetivo=="Participación":
        return (r["actividades"],r["valor"],-r["gini"],-r["saciedad"],-r["creditos"])
    if objetivo!="Valor educativo":
        raise ValueError("Objetivo desconocido.")
    return (r["valor"],r["min_valor"],-r["gini"],-r["saciedad"],-r["creditos"])

def optimizar(curso,iteraciones=1000,semilla=42,objetivo="Valor educativo",cancelar=lambda:False,progreso=lambda n:None):
    if type(iteraciones) is not int or not 1<=iteraciones<=100000:
        raise ValueError("Iteraciones entre 1 y 100000.")
    base={a.id:a.creditos for a in curso.actividades}
    mejor=base.copy()
    resultado=evaluar(curso,base)
    rng=random.Random(semilla)
    for i in range(iteraciones):
        if cancelar():
            return None
        candidato={a.id:rng.randint(a.minimo,a.maximo) for a in curso.actividades}
        r=evaluar(curso,candidato)
        if puntuar(r,objetivo)>puntuar(resultado,objetivo):
            mejor,resultado=candidato,r
        if i%50==0 or i+1==iteraciones:
            progreso(i+1)
    return mejor,resultado

def exportar(curso,creditos,ruta):
    resultado=evaluar(curso,creditos)
    with Path(ruta).open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.writer(f)
        w.writerow(["Actividad","Categoría","Horas","Peso educativo","Créditos actuales","Créditos evaluados"])
        for a in curso.actividades:
            w.writerow([a.nombre,a.categoria,a.horas,a.peso,a.creditos,creditos[a.id]])
        w.writerow([])
        w.writerow(["Perfil","Horas","Créditos","Valor educativo","Actividades","Selección"])
        for r in resultado["perfiles"]:
            w.writerow([r["perfil"],r["horas"],r["creditos"],r["valor"],r["actividades"],"; ".join(r["seleccion"])])
        w.writerow(["Gini",resultado["gini"]])
