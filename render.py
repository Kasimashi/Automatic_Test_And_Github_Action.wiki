# coding: utf-8
import win32com.client as win32
import sys
import os
import yaml
import shutil

## WdCaptionPosition
# Spécifie la position du texte des étiquettes de légende.
wdCaptionPositionAbove = 0 ## L'étiquette de légende est placée dans la partie supérieure.
wdCaptionPositionBelow = 1 ## L'étiquette de légende est placée dans la partie inférieure.

## WdGoToDirection
# Définit la position sur laquelle une sélection ou le point d'insertion est déplacé, par rapport à un objet donné, ou à lui-même.
wdGoToFirst = 1 ## Première instance de l'objet spécifié.

##  (WdBreakType)
wdSectionBreakNextPage = 2 ##Saut de section sur la page suivante.
wdSectionBreakContinuous = 3 ## Nouvelle section, sans saut de page correspondant.

## (WdGoToItem)
# Définit le type d'élément avant lequel le point d'insertion ou la sélection sera déplacé.
wdGoToLine = 3 ## Ligne
wdGoToHeading = 11 ## Titre
wdGoToSection = 0 ## Section.

## WdUnits
# Définit l'unité de mesure à utiliser.
wdSection = 8 ## Section
wdLine = 5 ## Ligne
wdParagraph = 4 ## Paragraphe

def list_files_in_path_by_extension(fullpath, waited_extension):
    files = []
    for f in os.listdir(fullpath):
        if os.path.isfile(os.path.join(fullpath, f)):
            extension = f.split('.')[-1]
            if (extension == waited_extension):
                files.append(f)
    return files


def delete_file(filepath):
    # Force using \\ because / is not supported by del cmd
    filepath = filepath.replace("/", "\\")
    os.system("del %s" % filepath)

def insert_data (sec_, md_filepath_):
    ##Delete previous session if exist
    doc.Sections(sec_).Range.Delete()
    ## Insère un saut de page, de colonne ou de section.
    word.Selection.InsertBreak(Type=wdSectionBreakContinuous)
    ## Place le pointeur vers la section ou on veut placer les données
    word.Selection.GoTo(What=wdGoToSection, Which=wdGoToFirst, Count=sec_)

    tmp_doc_path = dirpath + "/tmp/tmp_word.docx"
    md_full_path = dirpath + "/" + md_filepath_

    print("Processing Pandoc for %s..." % md_full_path)
    rc = os.system("pandoc.exe -F mermaid-filter.cmd -s -f markdown -o %s %s --data-dir ./" % (tmp_doc_path, md_full_path))
    if rc != 0:
        print("Error in processing pandoc cmd")
        exit(1)

    ## Insère tout ou partie du fichier spécifié.
    word.Selection.InsertFile(FileName= tmp_doc_path)
    delete_file(tmp_doc_path)

def table_style(TableStyle_, sec_):
    for tbl in doc.Sections(sec_).Range.Tables:
        tbl.Style = TableStyle_

# Insert la table des images
def table_caption(sec_):
    for tbl in doc.Sections(sec_).Range.Tables:
        tbl.Select()
        if (not tbl.Title==''):
            word.Selection.GoToPrevious (wdGoToLine)
            word.Selection.Expand(wdLine)
    
            word.Selection.Delete()

            tbl.Range.InsertCaption(Label="Table", TitleAutoText="", Title=". " \
            + tbl.Title, Position=wdCaptionPositionAbove, ExcludeLabel=0)

# Insert les images
def figure_caption(sec_):

    for fgr in doc.Sections(sec_).Range.InlineShapes:
        fgr.Select()
        if (not fgr.AlternativeText=='' and not fgr.AlternativeText=='---' and not fgr.AlternativeText=='***' and not fgr.AlternativeText=='___'):
            fgr.Range.InsertCaption(Label="Figure", TitleAutoText="", Title=". " \
            + fgr.AlternativeText, Position=wdCaptionPositionBelow, ExcludeLabel=0)
            word.Selection.GoToNext (wdGoToLine)
            word.Selection.GoToNext (wdGoToLine)
            word.Selection.Expand(wdParagraph)

            word.Selection.Delete()

def structure_verification(sec_):
    ## Sélectionne l'objet spécifié.
    doc.Sections(sec_).Range.Select()
    ## Renvoie un objet Range qui représente la position de début de l'élément spécifié, par exemple une page, un signet ou un champ.
    word.Selection.Range.GoTo(What=wdGoToHeading, Which=wdGoToFirst)
    ## Déplace ou étend la sélection vers le début de l’unité précisée. Cette méthode renvoie un nombre entier qui indique le nombre de caractères correspondant au déplacement de la sélection, ou elle renvoie la valeur 0 (zéro) si le déplacement a échoué. Cette méthode revient à utiliser la touche ORIGINE.
    word.Selection.HomeKey(wdLine)
    ## Développe la sélection spécifiée.
    word.Selection.Expand(wdParagraph)
#    word.Selection.Range.Bookmarks("\line").Select

def update_fields():
    doc.Fields.Update()

def is_program_installed(program_name):    
    """Check whether program_name is installed."""
    return shutil.which(program_name)
##############################" MAIN PROGRAM ###################################
if (len(sys.argv)==2):
    structure_yml_path = sys.argv[1]
else:
    print ("usage : python render.py <yml_file>")
    quit()

import subprocess

## current folder:
dirpath = os.getcwd()
  
## Installed pandoc
if (is_program_installed("pandoc") != None):
    print('pandoc installed!')
else:
    print('Installing pandoc ...')
    msi_location = dirpath + "\\pandoc-2.19.2-windows-x86_64.msi"
    print(msi_location)
    rc = subprocess.call('msiexec /i %s' % (msi_location), shell=True)
    if rc != 0:
        exit(1)
    
## Installed npm
if (is_program_installed("npm") != None):
    print('npm installed!')
else:
    print('Installing npm ...')
    msi_location2 = dirpath + "\\node-v18.12.1-x64.msi"
    print(msi_location2)
    rc = subprocess.call('msiexec /i %s' % (msi_location2), shell=True)
    if rc != 0:
        print("Error happenned in node-v18.12.1-x64.msi")
        exit(1)
    else:
        print("Restart the .bat file to generate the documentation")
        exit(0)
   
print("Install mermaid-filter ...")
os.system('npm config set proxy  "http://gateway.schneider.zscaler.net:80"')
os.system("npm i -g mermaid-filter")
    
## take data from YAML file
yml_file = open( "./%s" % structure_yml_path )
yml_data = yml_file.read()
yml_file.close()

yml_data = yaml.load(yml_data,Loader=yaml.FullLoader)
word = win32.Dispatch('Word.Application')

word.Visible = yml_data["script"]["word"]["visible"]
TableStyle = yml_data["general"]["table_style"]
template = yml_data["general"]["template"]
dest_word_file = yml_data["general"]["dest_word_file"]
sec = yml_data["general"]["first_sec"]
folder_processing = yml_data["general"]["folder_proccess"]
processing_extension = "md"

shutil.copyfile(template, dest_word_file)

IsFileExist = os.path.isfile(dirpath + '/' + dest_word_file) 

if (IsFileExist == True):
    doc = word.Documents.Open(dirpath + '/' + dest_word_file)
    print("Using template file %s ..." % template)
    ## Process a directory
    if folder_processing:
        md_folder = yml_data["folder_processing"]["md_folder"]
        print("Processing all files in %s folder with extension %s" % (md_folder,processing_extension))
        files = list_files_in_path_by_extension(dirpath + '/' + md_folder, processing_extension)
        for md_file in files:
            filepath = md_file
            if (yml_data["script"]["actions"]["structure_verification"] == "yes"):
                structure_verification(sec)
            if (yml_data["script"]["actions"]["change_data"] == "yes"):
                insert_data(sec, md_folder + filepath)
            if (yml_data["script"]["actions"]["table_style"] == "yes"):
                table_style(TableStyle, sec)
            if (yml_data["script"]["actions"]["table_caption"] == "yes"):
                table_caption(sec)
            if (yml_data["script"]["actions"]["figure_caption"] == "yes"):
                figure_caption(sec)
            sec = sec + 1
    ## Process by section
    else:
        print("Processing using sections")
        print('Les sections suivantes vont être modifiée:')
        for j in yml_data["sections"]:
            if not j["action"] == "ignore":
                print('Section %s: "%s"' % (sec, j["md_file"]))
                filepath = j["md_file"]
                if (yml_data["script"]["actions"]["structure_verification"] == "yes"):
                    structure_verification(sec)
                if (yml_data["script"]["actions"]["change_data"] == "yes"):
                    insert_data(sec, filepath)
                if (yml_data["script"]["actions"]["table_style"] == "yes"):
                    table_style(TableStyle, sec)
                if (yml_data["script"]["actions"]["table_caption"] == "yes"):
                    table_caption(sec)
                if (yml_data["script"]["actions"]["figure_caption"] == "yes"):
                    figure_caption(sec)
                sec = sec + 1
else :
 print("template file %s doesn't exist" % template)
 
if (yml_data["script"]["actions"]["update_fields"] == "yes"):
    update_fields()
if (yml_data["script"]["word"]["save"] == "yes"):
    doc.Save()
if (yml_data["script"]["word"]["close"] == "yes"):
    doc.Close()
