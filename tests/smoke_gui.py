"""Prueba funcional de la ventana en un host con escritorio."""
from escritorio.app import App
from escritorio.motor import ejemplo
def main():
    app=App()
    app.update()
    app.nb.select(app.res); app.update(); app.simular(); app.update()
    assert len(app.rt.get_children())==len(ejemplo().perfiles)
    assert len(app.ct.get_children())==len(ejemplo().actividades)
    app.nuevo(); app.simular()
    assert len(app.rt.get_children())==1
    app.destroy()
if __name__=="__main__": main()
