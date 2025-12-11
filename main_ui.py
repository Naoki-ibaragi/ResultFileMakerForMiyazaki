"""
一番トップのメインUIを作るモジュール
"""
import json
import customtkinter
import tkinter as tk
import mainfunction as mf
import subfunction as sf
import toplevel
import settings
import threading
import queue

FONT_TYPE = "meiryo"
BORDER_WIDTH=2

class App(customtkinter.CTk):

    def __init__(self):
        super().__init__()

        # メンバー変数の設定
        self.fonts = (FONT_TYPE, 15)
        # フォームサイズ設定
        if settings.DEBUG == True:
            self.title("ResulFileMaker Ver2 DEBUG ver")
        else:
            self.title(f"ResulFileMaker Ver2 {settings.VERSION}")
        self.geometry("1280x650+50+50")
        self.resizable(False,False)

        json_file=open("address_setting.json","r")
        self.address_dict=json.load(json_file)

        # フォームのセットアップをする
        self.setup_form()

        json_file.close()
    
    def setup_form(self):
        # CustomTkinter のフォームデザイン設定
        customtkinter.set_appearance_mode("light")  # Modes: system (default), light, dark
        customtkinter.set_default_color_theme("blue")  # Themes: blue (default), dark-blue, green

        #topのメニューバーの設定
        self.menubar=MenuBar(self)
        self.config(menu=self.menubar)
       
        self.grid_rowconfigure(0,weight=1)
        self.grid_columnconfigure(1,weight=1)

        #機種名・ATP工注・スタートボタン・処理ログが入るフレーム
        self.left_frame=LeftFrame(self,self.address_dict["MACHINE_NAME"])
        self.left_frame.grid(row=0,column=0,pady=(0,0),sticky="nsew",rowspan=3)

        #各測定結果とULDのFTP関連設定が入るフレーム
        self.right_frame=RightFrame(self,self.address_dict)
        self.right_frame.grid(row=0,column=1,pady=(0,0),sticky="nsew")

#topのmenubar
class MenuBar(tk.Menu):
    def __init__(self,master):
        super().__init__(master)
        self.add_command(label="アドレス設定",command=self.open_setting_window)
        #self.add_command(label="レシピ設定",command=self.open_password_window) #recipeウインドウは一旦使わない、tblファイルを参照するため
        self.add_command(label="バージョン情報",command=self.open_version_info)

        self.version_window=None
        self.setting_window=None
        self.recipe_window=None

    def open_version_info(self):
        if self.version_window is None or not self.version_window.winfo_exists():
            self.version_window=toplevel.VersionWindow(self)
            self.version_window.attributes("-topmost",True)
        else:
            self.version_window.focus()

    def open_setting_window(self):
        if self.setting_window is None or not self.setting_window.winfo_exists():
            self.setting_window=toplevel.SettingWindow(self)
            self.setting_window.attributes("-topmost",True)
        else:
            self.setting_window.focus()

    #レシピ設定は先にパスワードを聞く
    def open_password_window(self):
        password=""
        #パスワードが一致するもしくはキャンセルボタンが押されるまで繰り返す
        while password!=None and password!=settings.PASSWORD:
            dialog=customtkinter.CTkInputDialog(text="パスワードを入力：",title="パスワード")
            password=dialog.get_input()

        if password==settings.PASSWORD:
            if self.recipe_window is None or not self.recipe_window.winfo_exists():
                self.recipe_window=toplevel.RecipeWindow(self)
                self.recipe_window.attributes("-topmost",True)
            else:
                self.recipe_window.focus()

class LeftFrame(customtkinter.CTkFrame):
    def __init__(self,master,machine_name):
        super().__init__(master)
        self._border_width=BORDER_WIDTH
        self.log_queue=queue.Queue()

        #装置名
        self.MachineLabel=customtkinter.CTkLabel(self,text=f"装置：{machine_name}",font=(FONT_TYPE,24))
        self.MachineLabel.grid(row=0,column=0,padx=10,pady=(10,0),sticky="w")

        #機種名ラベル 
        self.TypeNameLabel=customtkinter.CTkLabel(self,text="生産品名",font=(FONT_TYPE,18))
        self.TypeNameLabel.grid(row=1,column=0,padx=10,pady=(10,0),sticky="w")

        #機種名入力ボックス
        self.TypeNameEntry=customtkinter.CTkEntry(self,placeholder_text="Input TypeName",width=200)
        if settings.DEBUG:
            self.TypeNameEntry.insert(0,"test")
        self.TypeNameEntry.grid(row=2,column=0,padx=10,pady=(0,0),sticky="w")

        #ロット名ラベル
        self.LotNameLabel=customtkinter.CTkLabel(self,text="ATP工注",font=(FONT_TYPE,18))
        self.LotNameLabel.grid(row=3,column=0,padx=10,pady=(10,0),sticky="w")

        #ロット名入力ボックス
        self.LotNameEntry=customtkinter.CTkEntry(self,placeholder_text="Input LotName",width=200)
        if settings.DEBUG:
            self.LotNameEntry.insert(0,"2331FZ018J")
        self.LotNameEntry.grid(row=4,column=0,padx=10,pady=(0,0),sticky="w")

        #処理スタートボタン
        self.MainStartButton=customtkinter.CTkButton(self,text="処理スタート",command=lambda:self.start_process(),font=(FONT_TYPE,20))
        self.MainStartButton.grid(row=1,column=1,padx=10,pady=(40,0),sticky="nsew",rowspan=4)

        #処理状況出力用テキストボックス
        self.LoggingTextBox=customtkinter.CTkTextbox(self,width=400,height=440)
        self.LoggingTextBox.grid(row=6,column=0,padx=10,pady=(10,10),sticky="nsew",columnspan=2)

        self.after(10,self.update_log)

    def log_message(self,message):
        """ログメッセージをキューに追加"""
        self.log_queue.put(message)
   
    def update_log(self):
        """キューからログメッセージを取り出してテキストボックスに表示"""
        try:
            while True:
                message = self.log_queue.get_nowait()
                self.LoggingTextBox.insert(tk.END, message + "\n")
                self.LoggingTextBox.see(tk.END)
        except queue.Empty:
            pass
        self.after(10, self.update_log)

    def start_process(self):
        #ログテキストボックスを初期化
        self.LoggingTextBox.delete("0.0","end")
        self.MainStartButton.configure(state="disabled")
        """新しいスレッドでプロセスを開始"""
        self.process_thread = threading.Thread(target=mf.start_main,args=(app,),daemon=True)
        self.process_thread.start()

class RightFrame(customtkinter.CTkFrame):
    def __init__(self,master,initial_path):
        super().__init__(master)

        #jsonデータ
        self._border_width=BORDER_WIDTH
        self.dc1=initial_path["DC1"]
        self.ac1=initial_path["AC1"]
        self.ac2=initial_path["AC2"]
        self.dc2=initial_path["DC2"]
        self.surf=initial_path["SURF"]
        self.back=initial_path["BACK"]
        self.ftp_ip=initial_path["FTP"]["IP"]
        self.ftp_port=initial_path["FTP"]["PORT"]
        self.ftp_id=initial_path["FTP"]["ID"]
        self.ftp_pw=initial_path["FTP"]["PW"]
        self.ftp_folder=initial_path["FTP"]["FOLDER"]
        self.output=initial_path["OUTPUT"]
        #self.copyto=initial_path["COPY"]
        self.copyto=""
        self.recipe=initial_path["RECIPE"]
        self.testpattern=initial_path["TESTPATTERN"]
        self.tmp=initial_path["TMP"]

        #topラベルフレーム
        self.labelframe=tk.LabelFrame(self,text="テストアドレス設定",font=(FONT_TYPE,20),background="#d9d9d9")
        self.labelframe.grid(row=0,column=0,padx=10,pady=(10,10),sticky="w")
        #DC1ラベル
        self.label=customtkinter.CTkLabel(self.labelframe,text="DC1",font=(FONT_TYPE,16))
        self.label.grid(row=0,column=0,padx=10,pady=(5,0),sticky="w")
        #DC1入力ボックス
        self.DC1PathEntry=customtkinter.CTkEntry(self.labelframe,placeholder_text="DirPath")
        self.DC1PathEntry.grid(row=0,column=1,padx=10,pady=(5,0),sticky="ew",columnspan=7)
        self.DC1PathEntry.insert(0,self.dc1)
        self.DC1PathEntry.configure(state="readonly")
        #DC1パス選択ボタン
        self.DC1PathButton=customtkinter.CTkButton(self.labelframe,text="接続確認",command=lambda:sf.path_check(self.DC1PathEntry.get()))
        self.DC1PathButton.grid(row=0,column=8,padx=10,pady=(5,0),sticky="w")

        #AC1ラベル
        self.label=customtkinter.CTkLabel(self.labelframe,text="AC1",font=(FONT_TYPE,16))
        self.label.grid(row=1,column=0,padx=10,pady=(10,0),sticky="w")
        #AC1入力ボックス
        self.AC1PathEntry=customtkinter.CTkEntry(self.labelframe,placeholder_text="DirPath")
        self.AC1PathEntry.grid(row=1,column=1,padx=10,pady=(10,0),sticky="ew",columnspan=7)
        self.AC1PathEntry.insert(0,self.ac1)
        self.AC1PathEntry.configure(state="readonly")
        #AC1パス選択ボタン
        self.AC1PathButton=customtkinter.CTkButton(self.labelframe,text="接続確認",command=lambda:sf.path_check(self.AC1PathEntry.get()))
        self.AC1PathButton.grid(row=1,column=8,padx=10,pady=(10,0),sticky="w")

        #AC2ラベル
        self.label=customtkinter.CTkLabel(self.labelframe,text="AC2",font=(FONT_TYPE,16))
        self.label.grid(row=2,column=0,padx=10,pady=(10,0),sticky="w")
        #ロット名入力ボックス
        self.AC2PathEntry=customtkinter.CTkEntry(self.labelframe,placeholder_text="DirPath")
        self.AC2PathEntry.grid(row=2,column=1,padx=10,pady=(10,0),sticky="ew",columnspan=7)
        self.AC2PathEntry.insert(0,self.ac2)
        self.AC2PathEntry.configure(state="readonly")
        #AC2パス選択ボタン
        self.AC2PathButton=customtkinter.CTkButton(self.labelframe,text="接続確認",command=lambda:sf.path_check(self.AC2PathEntry.get()))
        self.AC2PathButton.grid(row=2,column=8,padx=10,pady=(10,0),sticky="w")

        #DC2ラベル
        self.label=customtkinter.CTkLabel(self.labelframe,text="DC2",font=(FONT_TYPE,16))
        self.label.grid(row=3,column=0,padx=10,pady=(10,0),sticky="w")
        #ロット名入力ボックス
        self.DC2PathEntry=customtkinter.CTkEntry(self.labelframe,placeholder_text="DirPath")
        self.DC2PathEntry.grid(row=3,column=1,padx=10,pady=(10,0),sticky="ew",columnspan=7)
        self.DC2PathEntry.insert(0,self.dc2)
        self.DC2PathEntry.configure(state="readonly")
        #DC2パス選択ボタン
        self.DC2PathButton=customtkinter.CTkButton(self.labelframe,text="接続確認",command=lambda:sf.path_check(self.DC2PathEntry.get()))
        self.DC2PathButton.grid(row=3,column=8,padx=10,pady=(10,0),sticky="w")

        #表外観ラベル
        self.label=customtkinter.CTkLabel(self.labelframe,text="表面外観",font=(FONT_TYPE,16))
        self.label.grid(row=4,column=0,padx=10,pady=(10,0),sticky="w")
        #ロット名入力ボックス
        self.SurfacePathEntry=customtkinter.CTkEntry(self.labelframe,placeholder_text="DirPath")
        self.SurfacePathEntry.grid(row=4,column=1,padx=10,pady=(10,0),sticky="ew",columnspan=7)
        self.SurfacePathEntry.insert(0,self.surf)
        self.SurfacePathEntry.configure(state="readonly")
        #表外観パス選択ボタン
        self.SurfacePathButton=customtkinter.CTkButton(self.labelframe,text="接続確認",command=lambda:sf.path_check(self.SurfacePathEntry.get()))
        self.SurfacePathButton.grid(row=4,column=8,padx=10,pady=(10,0),sticky="w")

        #裏外観ラベル
        self.label=customtkinter.CTkLabel(self.labelframe,text="裏面外観",font=(FONT_TYPE,16))
        self.label.grid(row=5,column=0,padx=10,pady=(10,0),sticky="w")
        #ロット名入力ボックス
        self.BackPathEntry=customtkinter.CTkEntry(self.labelframe,placeholder_text="DirPath")
        self.BackPathEntry.grid(row=5,column=1,padx=10,pady=(10,0),sticky="ew",columnspan=7)
        self.BackPathEntry.insert(0,self.back)
        self.BackPathEntry.configure(state="readonly")
        #裏外観パス選択ボタン
        self.BackPathButton=customtkinter.CTkButton(self.labelframe,text="接続確認",command=lambda:sf.path_check(self.BackPathEntry.get()))
        self.BackPathButton.grid(row=5,column=8,padx=10,pady=(10,0),sticky="w")

        #ULDラベル
        self.label=customtkinter.CTkLabel(self.labelframe,text="ULD(Tray)\nFTP関連",font=(FONT_TYPE,16))
        self.label.grid(row=6,column=0,padx=10,pady=(20,0),sticky="nsew",rowspan=2)
        #ULD IPラベル
        self.label=customtkinter.CTkLabel(self.labelframe,text="IP address")
        self.label.grid(row=6,column=1,padx=10,pady=(20,0),sticky="w")
        #ULD IP入力ボックス
        self.ULDIPEntry=customtkinter.CTkEntry(self.labelframe,placeholder_text="IP address")
        self.ULDIPEntry.grid(row=6,column=2,padx=10,pady=(20,0),sticky="w")
        self.ULDIPEntry.insert(0,self.ftp_ip)
        self.ULDIPEntry.configure(state="readonly")

        #ULD IDラベル
        self.label=customtkinter.CTkLabel(self.labelframe,text="ID")
        self.label.grid(row=6,column=4,padx=10,pady=(20,0),sticky="w")
        #ULD ID入力ボックス
        self.ULDIdEntry=customtkinter.CTkEntry(self.labelframe,placeholder_text="ID",width=110)
        self.ULDIdEntry.grid(row=6,column=5,padx=10,pady=(20,0),sticky="w")
        self.ULDIdEntry.insert(0,self.ftp_id)
        self.ULDIdEntry.configure(state="readonly")
        #ULD Passwordラベル
        self.label=customtkinter.CTkLabel(self.labelframe,text="PW")
        self.label.grid(row=6,column=6,padx=10,pady=(20,0),sticky="w")
        #ULD Password入力ボックス
        self.ULDPWEntry=customtkinter.CTkEntry(self.labelframe,placeholder_text="Password",width=110)
        self.ULDPWEntry.grid(row=6,column=7,padx=10,pady=(20,0),sticky="w")
        self.ULDPWEntry.insert(0,self.ftp_pw)
        self.ULDPWEntry.configure(state="readonly")
        #ULD Folder@FTPサーバーラベル
        self.label=customtkinter.CTkLabel(self.labelframe,text="Folder")
        self.label.grid(row=7,column=1,padx=10,pady=(10,10),sticky="w")
        #ULD Folder@FTP入力ボックス
        self.ULDDirEntry=customtkinter.CTkEntry(self.labelframe,placeholder_text="DirPath")
        self.ULDDirEntry.grid(row=7,column=2,padx=10,pady=(10,10),sticky="ew",columnspan=6)
        self.ULDDirEntry.insert(0,self.ftp_folder)
        self.ULDDirEntry.configure(state="readonly")
        #FTP接続確認ボタン
        self.FTPPathButton=customtkinter.CTkButton(self.labelframe,text="接続確認",command=lambda:sf.ftp_path_check(self.ULDIPEntry.get(),self.ULDIdEntry.get(),self.ULDPWEntry.get(),self.ULDDirEntry.get()))
        self.FTPPathButton.grid(row=6,column=8,padx=10,pady=(10,0),sticky="w",rowspan=2)

        #middleラベルフレーム
        self.labelframe=tk.LabelFrame(self,text="データ出力先設定",font=(FONT_TYPE,20),background="#d9d9d9")
        self.labelframe.grid(row=1,column=0,padx=10,pady=(0,5),sticky="w")

        #マージデータ出力先ラベル
        self.label=customtkinter.CTkLabel(self.labelframe,text="マージ出力先",font=(FONT_TYPE,14))
        self.label.grid(row=0,column=0,padx=10,pady=(5,0),sticky="w")
        #マージデータ出力先入力ボックス
        self.ResultPathEntry=customtkinter.CTkEntry(self.labelframe,placeholder_text="選択したフォルダの中にATP工注名でフォルダを作成",width=520)
        self.ResultPathEntry.grid(row=0,column=1,padx=10,pady=(5,0),sticky="w")
        self.ResultPathEntry.insert(0,self.output)
        self.ResultPathEntry.configure(state="readonly")
        #マージデータ出力先選択ボタン
        self.ResultPathButton=customtkinter.CTkButton(self.labelframe,text="接続確認",command=lambda:sf.path_check(self.ResultPathEntry.get()))
        self.ResultPathButton.grid(row=0,column=2,padx=10,pady=(5,0),sticky="w")

        #生データコピー先ラベル(使用しない)
        self.label=customtkinter.CTkLabel(self.labelframe,text="トレイデータコピー先",font=(FONT_TYPE,12))
        self.label.grid(row=1,column=0,padx=10,pady=(10,10),sticky="w")
        #生データコピー先入力ボックス
        self.OriginalDataPathEntry=customtkinter.CTkEntry(self.labelframe,placeholder_text="ここは使用しません",width=520)
        self.OriginalDataPathEntry.grid(row=1,column=1,padx=10,pady=(10,10),sticky="w")
        self.OriginalDataPathEntry.configure(state="readonly")
        #生データコピー先選択ボタン
        self.OriginalDataPathButton=customtkinter.CTkButton(self.labelframe,text="未使用")
        self.OriginalDataPathButton.grid(row=1,column=2,padx=10,pady=(10,10),sticky="w")
    
        #bottomラベルフレーム
        self.labelframe=tk.LabelFrame(self,text="その他設定",font=(FONT_TYPE,20),background="#d9d9d9")
        self.labelframe.grid(row=2,column=0,padx=10,pady=(0,5),sticky="w")
        #作業フォルダラベル
        self.label=customtkinter.CTkLabel(self.labelframe,text="一時作業フォルダ",font=(FONT_TYPE,14))
        self.label.grid(row=0,column=0,padx=10,pady=(5,5),sticky="w")
        #作業フォルダ入力ボックス
        self.TmpPathEntry=customtkinter.CTkEntry(self.labelframe,placeholder_text="Result Dir",width=525)
        self.TmpPathEntry.grid(row=0,column=1,padx=10,pady=(5,10),sticky="w")
        self.TmpPathEntry.insert(0,self.tmp)
        self.TmpPathEntry.configure(state="readonly")
        #作業フォルダ選択ボタン
        self.TmpPathButton=customtkinter.CTkButton(self.labelframe,text="接続確認",command=lambda:sf.path_check(self.TmpPathEntry.get()))
        self.TmpPathButton.grid(row=0,column=2,padx=10,pady=(5,10),sticky="w")

        #レシピフォルダラベル
        self.label=customtkinter.CTkLabel(self.labelframe,text="testpatternファイル",font=(FONT_TYPE,12))
        self.label.grid(row=1,column=0,padx=10,pady=(0,10),sticky="w")
        #作業フォルダ入力ボックス
        self.TestPatternPathEntry=customtkinter.CTkEntry(self.labelframe,placeholder_text="testpattern file",width=525)
        self.TestPatternPathEntry.grid(row=1,column=1,padx=10,pady=(0,10),sticky="w")
        self.TestPatternPathEntry.insert(0,self.testpattern)
        self.TestPatternPathEntry.configure(state="readonly")
        #作業ファイル選択ボタン
        self.TestPatternPathButton=customtkinter.CTkButton(self.labelframe,text="接続確認",command=lambda:sf.path_check(self.TestPatternPathEntry.get()))
        self.TestPatternPathButton.grid(row=1,column=2,padx=10,pady=(0,10),sticky="w")

        #レシピフォルダラベル
        self.label=customtkinter.CTkLabel(self.labelframe,text="レシピ(TBL)フォルダ",font=(FONT_TYPE,12))
        self.label.grid(row=2,column=0,padx=10,pady=(0,10),sticky="w")
        #作業フォルダ入力ボックス
        self.RecipePathEntry=customtkinter.CTkEntry(self.labelframe,placeholder_text="TBL Dir",width=525)
        self.RecipePathEntry.grid(row=2,column=1,padx=10,pady=(0,10),sticky="w")
        self.RecipePathEntry.insert(0,self.recipe)
        self.RecipePathEntry.configure(state="readonly")
        #作業フォルダ選択ボタン
        self.RecipePathButton=customtkinter.CTkButton(self.labelframe,text="接続確認",command=lambda:sf.path_check(self.RecipePathEntry.get()))
        self.RecipePathButton.grid(row=2,column=2,padx=10,pady=(0,10),sticky="w")


if __name__ == "__main__":
    # アプリケーション実行
    app = App()
    #print(app.winfo_screenwidth()) #ディスプレイの横幅
    #print(app.winfo_screenheight()) #ディスプレイの縦幅
    #app._state_before_windows_set_titlebar_color="zoomed" #起動時の最大化処理
    app.mainloop()
