# -*- coding: utf-8 -*-
"""Auditor de documentacao: apenas le o modelo e lista pendencias."""
import io
from pyrevit import revit, DB, forms, script

doc = revit.doc
saida = script.get_output()
achados = []  # (problema, item, id)


def anotar(problema, item, ident=None):
    achados.append((problema, item, ident))


def nome(elemento):
    return DB.Element.Name.GetValue(elemento)


def coletar(classe):
    return DB.FilteredElementCollector(doc).OfClass(classe)


# 1. Vistas fora de pranchas e pranchas vazias
em_pranchas = set()
for prancha in coletar(DB.ViewSheet):
    if prancha.IsPlaceholder:
        continue
    vistas = prancha.GetAllPlacedViews()
    for ident in vistas:
        em_pranchas.add(ident)
    tabelas = DB.FilteredElementCollector(doc, prancha.Id).OfClass(DB.ScheduleSheetInstance)
    tem_tabela = any(not t.IsTitleblockRevisionSchedule for t in tabelas)
    if vistas.Count == 0 and not tem_tabela:
        anotar("Prancha sem vistas nem tabelas",
               u"{} - {}".format(prancha.SheetNumber, nome(prancha)), prancha.Id)

tipos_de_vista = (DB.ViewType.FloorPlan, DB.ViewType.CeilingPlan, DB.ViewType.Elevation,
                  DB.ViewType.Section, DB.ViewType.Detail, DB.ViewType.ThreeD,
                  DB.ViewType.DraftingView)
for vista in coletar(DB.View):
    if vista.IsTemplate or vista.ViewType not in tipos_de_vista:
        continue
    if vista.Id not in em_pranchas:
        anotar("Vista fora de prancha", nome(vista), vista.Id)

# 2. Marca de tipo vazia ou repetida (somente tipos usados no modelo)
categorias = [("Portas", DB.BuiltInCategory.OST_Doors),
              ("Janelas", DB.BuiltInCategory.OST_Windows),
              ("Paredes", DB.BuiltInCategory.OST_Walls),
              ("Pisos", DB.BuiltInCategory.OST_Floors)]
for rotulo, categoria in categorias:
    usados = {}
    for item in DB.FilteredElementCollector(doc).OfCategory(categoria).WhereElementIsNotElementType():
        tipo = doc.GetElement(item.GetTypeId())
        if tipo is not None:
            usados[tipo.Id] = tipo
    marcas = {}
    for tipo in usados.values():
        parametro = tipo.get_Parameter(DB.BuiltInParameter.ALL_MODEL_TYPE_MARK)
        if parametro is None:
            continue
        marca = (parametro.AsString() or u"").strip()
        if not marca:
            anotar(u"{}: tipo sem marca".format(rotulo), nome(tipo), tipo.Id)
        else:
            marcas.setdefault(marca, []).append(tipo)
    for marca, tipos in marcas.items():
        if len(tipos) > 1:
            for tipo in tipos:
                anotar(u"{}: marca '{}' repetida".format(rotulo, marca), nome(tipo), tipo.Id)

# 3. Ambientes
ambientes = DB.FilteredElementCollector(doc).OfCategory(
    DB.BuiltInCategory.OST_Rooms).WhereElementIsNotElementType()
for ambiente in ambientes:
    if ambiente.Location is None:
        anotar("Ambiente nao colocado", nome(ambiente), ambiente.Id)
    elif ambiente.Area <= 0:
        anotar("Ambiente sem area (aberto ou redundante)", nome(ambiente), ambiente.Id)

# 4. Avisos do Revit
for aviso in doc.GetWarnings():
    ids = list(aviso.GetFailingElements())
    anotar("Aviso do Revit", aviso.GetDescriptionText(), ids[0] if ids else None)

# Relatorio
resumo = {}
for problema, _, _ in achados:
    resumo[problema] = resumo.get(problema, 0) + 1
saida.print_md(u"# Auditoria: {} pendencias".format(len(achados)))
for problema in sorted(resumo):
    print(u"{}: {}".format(problema, resumo[problema]))
saida.print_md(u"## Detalhes")
for problema, item, ident in sorted(achados, key=lambda a: a[0]):
    link = saida.linkify(ident) if ident else ""
    print(u"{} | {} {}".format(problema, item, link))

if achados and forms.alert("Salvar o relatorio em CSV?", yes=True, no=True):
    caminho = forms.save_file(file_ext="csv", default_name="auditoria")
    if caminho:
        with io.open(caminho, "w", encoding="utf-8-sig") as arquivo:
            arquivo.write(u"Problema;Item\n")
            for problema, item, _ in achados:
                limpo = u"{}".format(item).replace(u'"', u"'")
                arquivo.write(u'"{}";"{}"\n'.format(problema, limpo))
