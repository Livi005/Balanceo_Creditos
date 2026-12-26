import csv
import random
import tempfile
import unittest
from pathlib import Path
from dataclasses import replace
from escritorio.motor import *
from src.profiles import PERFILES
from src.simulate import simular_estudiante

class MotorTest(unittest.TestCase):
    def setUp(self):
        self.c=ejemplo()
        self.base={a.id:a.creditos for a in self.c.actividades}
    def test_paridad_original(self):
        for p,orig in zip(self.c.perfiles,PERFILES.values()):
            self.assertEqual(list(simular(self.c,p,self.base)["seleccion"]),simular_estudiante(orig,self.base))
    def test_tiempo_y_no_repetidas(self):
        for p in self.c.perfiles:
            r=simular(self.c,p,self.base)
            self.assertLessEqual(r["horas"],p.tiempo+1e-9)
            self.assertEqual(len(set(r["seleccion"])),r["actividades"])
    def test_valor_exacto(self):
        r=evaluar(self.c)
        pesos={a.id:a.peso for a in self.c.actividades}
        self.assertAlmostEqual(r["valor"],sum(pesos[a] for f in r["perfiles"] for a in f["seleccion"]))
    def test_gini(self):
        self.assertEqual(gini([4,4,4]),0)
        self.assertEqual(gini([0,0]),0)
        self.assertAlmostEqual(gini([0,10]),.5)
    def test_curso_generico(self):
        a=Actividad("x","Lectura","Lectura",.5,.8,0,15,10)
        c=Curso("Literatura",(a,),(Perfil("Grupo",1,1,0,1),))
        self.assertEqual(evaluar(c)["valor"],.8)
    def test_saciedad(self):
        a=Actividad("x","X","Lúdica",1,.1,0,10,2,True)
        b=replace(a,id="y",nombre="Y")
        c=Curso("C",(a,b),(Perfil("P",1,0,3,5),))
        self.assertEqual(evaluar(c)["actividades"],1)
    def test_utilidad_no_positiva(self):
        a=Actividad("x","X","X",2,1,0,10,4)
        c=Curso("C",(a,),(Perfil("P",1,1,0,5),))
        self.assertEqual(evaluar(c)["actividades"],0)
    def test_reproducibilidad(self):
        self.assertEqual(optimizar(self.c,50,42),optimizar(self.c,50,42))
    def test_no_empeora(self):
        for objetivo in ["Valor educativo","Equidad","Participación"]:
            vals,r=optimizar(self.c,100,42,objetivo)
            self.assertGreaterEqual(puntuar(r,objetivo),puntuar(evaluar(self.c),objetivo))
            self.assertEqual(r,evaluar(self.c,vals))
    def test_limites(self):
        for a in self.c.actividades:
            bad=self.base.copy();bad[a.id]=a.maximo+1
            with self.assertRaises(ValueError):evaluar(self.c,bad)
    def test_invalidos(self):
        for a in [replace(self.c.actividades[0],horas=0),replace(self.c.actividades[0],peso=float("nan"))]:
            with self.assertRaises(ValueError):validar(replace(self.c,actividades=(a,)))
        with self.assertRaises(ValueError):validar(replace(self.c,actividades=(self.c.actividades[0],)*2))
    def test_cancelacion(self):
        self.assertIsNone(optimizar(self.c,100,cancelar=lambda:True))
    def test_guardar_cargar_exportar(self):
        with tempfile.TemporaryDirectory() as tmp:
            ruta=Path(tmp)/"curso.json"; guardar(self.c,ruta)
            self.assertEqual(cargar(ruta),self.c)
            out=Path(tmp)/"r.csv"; exportar(self.c,self.base,out)
            with out.open(encoding="utf-8-sig",newline="") as f:
                filas=list(csv.reader(f))
            self.assertEqual(filas[1][0],self.c.actividades[0].nombre)
            self.assertEqual(filas[-1][0],"Gini")
    def test_progreso(self):
        p=[]; optimizar(self.c,7,progreso=p.append)
        self.assertEqual(p[-1],7)
if __name__=="__main__": unittest.main()
