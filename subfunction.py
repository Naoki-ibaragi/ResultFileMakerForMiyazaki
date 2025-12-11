"""
メイン処理以外の関数モジュール
"""
import os
import tkinter as tk
import customtkinter
import json
from ftplib import FTP

#イニシャルパスの入ったjsonを更新する
def update_initialpath(window):
    machine_name=window.MachineNameEntry.get()
    dc1=window.DC1PathEntry.get()
    ac1=window.AC1PathEntry.get()
    ac2=window.AC2PathEntry.get()
    dc2=window.DC2PathEntry.get()
    surf=window.SurfacePathEntry.get()
    back=window.BackPathEntry.get()
    ftp_ip=window.ULDIPEntry.get()
    ftp_id=window.ULDIdEntry.get()
    ftp_pw=window.ULDPWEntry.get()
    ftp_folder=window.ULDDirEntry.get()
    output=window.ResultPathEntry.get()
    copyto=window.OriginalDataPathEntry.get()
    tmp=window.TmpPathEntry.get()
    testpattern=window.TestPatternPathEntry.get()
    recipe=window.RecipePathEntry.get()

    json_file=open("address_setting.json","r")
    address_dict=json.load(json_file)
    json_file.close()

    address_dict["MACHINE_NAME"]=machine_name
    address_dict["DC1"]=dc1
    address_dict["AC1"]=ac1
    address_dict["AC2"]=ac2
    address_dict["DC2"]=dc2
    address_dict["SURF"]=surf
    address_dict["BACK"]=back
    address_dict["FTP"]["IP"]=ftp_ip
    address_dict["FTP"]["ID"]=ftp_id
    address_dict["FTP"]["PW"]=ftp_pw
    address_dict["FTP"]["FOLDER"]=ftp_folder
    address_dict["OUTPUT"]=output
    address_dict["COPY"]=copyto
    address_dict["TMP"]=tmp
    address_dict["TESTPATTERN"]=testpattern
    address_dict["RECIPE"]=recipe

    json_file=open("address_setting.json","w")
    json.dump(address_dict,json_file,ensure_ascii=False)
    json_file.close()

    #メインウインドウの装置名を変更する
    window.master.master.left_frame.MachineLabel.configure(text=f'装置：{address_dict["MACHINE_NAME"]}')

    #メインウインドウのentryも変更する
    window.master.master.right_frame.DC1PathEntry.configure(state="normal")
    window.master.master.right_frame.DC1PathEntry.delete(0,tk.END)
    window.master.master.right_frame.DC1PathEntry.insert(0,dc1)
    window.master.master.right_frame.DC1PathEntry.configure(state="readonly")
    window.master.master.right_frame.AC1PathEntry.configure(state="normal")
    window.master.master.right_frame.AC1PathEntry.delete(0,tk.END)
    window.master.master.right_frame.AC1PathEntry.insert(0,ac1)
    window.master.master.right_frame.AC1PathEntry.configure(state="readonly")
    window.master.master.right_frame.AC2PathEntry.configure(state="normal")
    window.master.master.right_frame.AC2PathEntry.delete(0,tk.END)
    window.master.master.right_frame.AC2PathEntry.insert(0,ac2)
    window.master.master.right_frame.AC2PathEntry.configure(state="readonly")
    window.master.master.right_frame.DC2PathEntry.configure(state="normal")
    window.master.master.right_frame.DC2PathEntry.delete(0,tk.END)
    window.master.master.right_frame.DC2PathEntry.insert(0,dc2)
    window.master.master.right_frame.DC2PathEntry.configure(state="readonly")
    window.master.master.right_frame.DC2PathEntry.delete(0,tk.END)
    window.master.master.right_frame.SurfacePathEntry.configure(state="normal")
    window.master.master.right_frame.SurfacePathEntry.delete(0,tk.END)
    window.master.master.right_frame.SurfacePathEntry.insert(0,surf)
    window.master.master.right_frame.SurfacePathEntry.configure(state="readonly")
    window.master.master.right_frame.BackPathEntry.configure(state="normal")
    window.master.master.right_frame.BackPathEntry.delete(0,tk.END)
    window.master.master.right_frame.BackPathEntry.insert(0,back)
    window.master.master.right_frame.BackPathEntry.configure(state="readonly")
    window.master.master.right_frame.ULDIPEntry.configure(state="normal")
    window.master.master.right_frame.ULDIPEntry.delete(0,tk.END)
    window.master.master.right_frame.ULDIPEntry.insert(0,ftp_ip)
    window.master.master.right_frame.ULDIPEntry.configure(state="readonly")
    window.master.master.right_frame.ULDIdEntry.configure(state="normal")
    window.master.master.right_frame.ULDIdEntry.delete(0,tk.END)
    window.master.master.right_frame.ULDIdEntry.insert(0,ftp_id)
    window.master.master.right_frame.ULDIdEntry.configure(state="readonly")
    window.master.master.right_frame.ULDPWEntry.configure(state="normal")
    window.master.master.right_frame.ULDPWEntry.delete(0,tk.END)
    window.master.master.right_frame.ULDPWEntry.insert(0,ftp_pw)
    window.master.master.right_frame.ULDPWEntry.configure(state="readonly")
    window.master.master.right_frame.ULDDirEntry.configure(state="normal")
    window.master.master.right_frame.ULDDirEntry.delete(0,tk.END)
    window.master.master.right_frame.ULDDirEntry.insert(0,ftp_folder)
    window.master.master.right_frame.ULDDirEntry.configure(state="readonly")
    window.master.master.right_frame.ResultPathEntry.configure(state="normal")
    window.master.master.right_frame.ResultPathEntry.delete(0,tk.END)
    window.master.master.right_frame.ResultPathEntry.insert(0,output)
    window.master.master.right_frame.ResultPathEntry.configure(state="readonly")
    #window.master.master.right_frame.OriginalDataPathEntry.configure(state="normal")
    #window.master.master.right_frame.OriginalDataPathEntry.delete(0,tk.END)
    #window.master.master.right_frame.OriginalDataPathEntry.insert(0,copyto)
    #window.master.master.right_frame.OriginalDataPathEntry.configure(state="readonly")
    window.master.master.right_frame.TmpPathEntry.configure(state="normal")
    window.master.master.right_frame.TmpPathEntry.delete(0,tk.END)
    window.master.master.right_frame.TmpPathEntry.insert(0,tmp)
    window.master.master.right_frame.TmpPathEntry.configure(state="readonly")
    window.master.master.right_frame.TestPatternPathEntry.configure(state="normal")
    window.master.master.right_frame.TestPatternPathEntry.delete(0,tk.END)
    window.master.master.right_frame.TestPatternPathEntry.insert(0,testpattern)
    window.master.master.right_frame.TestPatternPathEntry.configure(state="readonly")
    window.master.master.right_frame.RecipePathEntry.configure(state="normal")
    window.master.master.right_frame.RecipePathEntry.delete(0,tk.END)
    window.master.master.right_frame.RecipePathEntry.insert(0,recipe)
    window.master.master.right_frame.RecipePathEntry.configure(state="readonly")

    window.destroy()

#フォルダを探してtargetEntryに書き込む
def search_folder(targetentry):
    here=os.path.abspath(os.path.dirname(__file__))

    window = tk.Tk() #filedialogをトップに持ってくるための設定
    window.wm_attributes('-topmost', 1)
    window.withdraw()   # this supress the tk window

    dir=tk.filedialog.askdirectory(parent=window,initialdir=here)
    if dir != "":
        targetentry.delete(0,tk.END)
        targetentry.insert(0,dir)

#ファイルを探してtargetEntryに書き込む
def search_file(targetentry):
    here=os.path.abspath(os.path.dirname(__file__))

    window = tk.Tk() #filedialogをトップに持ってくるための設定
    window.wm_attributes('-topmost', 1)
    window.withdraw()   # this supress the tk window

    dir=tk.filedialog.askopenfilename(parent=window,initialdir=here)
    if dir != "":
        targetentry.delete(0,tk.END)
        targetentry.insert(0,dir)


#接続確認をしたときの確認toplevel
class CheckPathWindow(customtkinter.CTkToplevel):
    def __init__(self,result):
        super().__init__()
        self.geometry("300x100+500+300")

        if result:
            self.label=customtkinter.CTkLabel(self,text="接続できました",font=("meiryo",20))
        else:
            self.label=customtkinter.CTkLabel(self,text="接続できませんでした\nパスを確認してください",font=("meiryo",20))
            self.geometry("300x150+500+300")
        self.CloseButton=customtkinter.CTkButton(self,text="閉じる",font=("meiryo",15),command=lambda:self.destroy(),width=100)
        self.label.grid(row=0,column=0,padx=(10,10),pady=(10,0))
        self.CloseButton.grid(row=1,column=0,padx=(100,100),pady=(10,10))

    def window_close(self,window):
        window.quit()

#接続確認をしてOKであればポップアップを表示する
def path_check(path):
    if os.path.exists(path):
        window=CheckPathWindow(True)
        window.wm_attributes('-topmost', 1)
    else:
        window=CheckPathWindow(False)
        window.wm_attributes('-topmost', 1)
    return

#ftpフォルダの接続チェック
def ftp_path_check(hostname,username,password,upload_src_path):
    # FTP接続/アップロード
    IP=hostname
    ID=username
    PW=password
    DIR=upload_src_path

    try:
        #元のコード
        ftp=FTP(IP,timeout=50)

        #ftp=FTP()
        #ftp.connect(IP,2121,timeout=50)
    except:
        window=CheckPathWindow(False)
        window.wm_attributes('-topmost', 1)
        return

    try:
        ftp.login(ID,PW)
    except:
        window=CheckPathWindow(False)
        window.wm_attributes('-topmost', 1)
        return

    try:    
        ftp.cwd(DIR)
    except:
        window=CheckPathWindow(False)
        window.wm_attributes('-topmost', 1)
        return

    window=CheckPathWindow(True)
    window.wm_attributes('-topmost', 1)

    return 
