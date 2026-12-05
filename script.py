# -*- coding: utf-8 -*-
"""Cota paredes retas na vista de planta ativa (extremidades e vaos).
Selecione paredes antes de clicar, ou nao selecione nada para cotar todas.
"""
from pyrevit import revit, DB, forms, script

doc = revit.doc
view = doc.ActiveView
AFASTAMENTO_MM = 8.0  # distancia no papel entre a face da parede e a cota

if not isinstance(view, DB.ViewPlan):
    forms.alert("Abra uma vista de planta.", exitscript=True)

paredes = [e for e in revit.get_selection().elements if isinstance(e, DB.Wall)]
if not paredes:
    if not forms.alert("Cotar TODAS as paredes visiveis nesta vista?", yes=True, no=True):
        script.exit()
    paredes = list(DB.FilteredElementCollector(doc, view.Id)
                   .OfClass(DB.Wall).WhereElementIsNotElementType())


def referencias(parede, origem, direcao):
    """Faces perpendiculares ao eixo da parede, uma por posicao."""
    opcoes = DB.Options()
    opcoes.ComputeReferences = True
    opcoes.View = view
    achadas = {}
    for solido in parede.get_Geometry(opcoes):
        if not isinstance(solido, DB.Solid):
            continue
        for face in solido.Faces:
            if not isinstance(face, DB.PlanarFace) or face.Reference is None:
                continue
            if abs(face.FaceNormal.DotProduct(direcao)) < 0.999:
                continue
            posicao = round((face.Origin - origem).DotProduct(direcao), 3)
            achadas[posicao] = face.Reference
    return [achadas[k] for k in sorted(achadas)]


criadas, ignoradas = 0, []
with revit.Transaction("Cotar paredes"):
    for parede in paredes:
        local = parede.Location
        if not isinstance(local, DB.LocationCurve) or not isinstance(local.Curve, DB.Line):
            ignoradas.append((parede.Id, "parede curva ou sem eixo reto"))
            continue
        p0 = local.Curve.GetEndPoint(0)
        p1 = local.Curve.GetEndPoint(1)
        direcao = (p1 - p0).Normalize()
        refs = referencias(parede, p0, direcao)
        if len(refs) < 2:
            ignoradas.append((parede.Id, "sem duas faces para cotar"))
            continue
        matriz = DB.ReferenceArray()
        for r in refs:
            matriz.Append(r)
        lado = parede.Orientation.Normalize()
        distancia = parede.Width / 2.0 + AFASTAMENTO_MM / 304.8 * view.Scale
        a = p0 + lado * distancia
        b = p1 + lado * distancia
        try:
            doc.Create.NewDimension(view, DB.Line.CreateBound(a, b), matriz)
            criadas += 1
        except Exception as erro:
            ignoradas.append((parede.Id, str(erro)))

saida = script.get_output()
print("Cotas criadas: {}".format(criadas))
print("Paredes ignoradas: {}".format(len(ignoradas)))
for ident, motivo in ignoradas:
    print("{} - {}".format(saida.linkify(ident), motivo))
