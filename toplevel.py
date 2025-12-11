"""
メインウインドウを親としたトップレベルウインドウを作るモジュール
"""
import customtkinter
import settings
import subfunction as sf
import json

#version情報を書いたtoplevel
class VersionWindow(customtkinter.CTkToplevel):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.geometry("300x100")

        self.label=customtkinter.CTkLabel(self,text="バージョン : {}\n\n作成者 : 高橋直己".format(settings.VERSION),font=(settings.FONT_TYPE,14))
        self.label.pack(padx=20,pady=20)

#各測定結果へのパスを設定するtoplevel
class SettingWindow(customtkinter.CTkToplevel):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.geometry("950x620+50+50")
        self.title("アドレス設定")

        self.initial_path=json.load(open("address_setting.json","r"))
        self.machine_name=self.initial_path["MACHINE_NAME"]
        self.dc1=self.initial_path["DC1"]
        self.ac1=self.initial_path["AC1"]
        self.ac2=self.initial_path["AC2"]
        self.dc2=self.initial_path["DC2"]
        self.surf=self.initial_path["SURF"]
        self.back=self.initial_path["BACK"]
        self.ftp_ip=self.initial_path["FTP"]["IP"]
        self.ftp_id=self.initial_path["FTP"]["ID"]
        self.ftp_pw=self.initial_path["FTP"]["PW"]
        self.ftp_folder=self.initial_path["FTP"]["FOLDER"]
        self.output=self.initial_path["OUTPUT"]
        #self.copyto=self.initial_path["COPY"]
        self.tmp=self.initial_path["TMP"]
        self.testpattern=self.initial_path["TESTPATTERN"]
        self.recipe=self.initial_path["RECIPE"]

        #フレームの説明ラベル
        self.TitleLabel=customtkinter.CTkLabel(self,text="アドレス設定",font=(settings.FONT_TYPE,20))
        self.TitleLabel.grid(row=0,column=0,padx=10,pady=(10,0),sticky="w",columnspan=8)

        #変更保存ボタン
        self.SaveButton=customtkinter.CTkButton(self,text="変更保存",command=lambda:sf.update_initialpath(self),fg_color="red")
        self.SaveButton.grid(row=0,column=8,padx=10,pady=(10,0),sticky="w")

        #装置名ラベル
        self.MachineLabel=customtkinter.CTkLabel(self,text="装置名",font=(settings.FONT_TYPE,18))
        self.MachineLabel.grid(row=1,column=0,padx=10,pady=(10,0),sticky="w")
        #装置名入力ボックス
        self.MachineNameEntry=customtkinter.CTkEntry(self,placeholder_text="MachineName")
        self.MachineNameEntry.grid(row=1,column=1,padx=10,pady=(10,0),sticky="ew",columnspan=7)
        self.MachineNameEntry.insert(0,self.machine_name)

        #DC1ラベル
        self.DC1Label=customtkinter.CTkLabel(self,text="DC1",font=(settings.FONT_TYPE,18))
        self.DC1Label.grid(row=2,column=0,padx=10,pady=(10,0),sticky="w")
        #DC1入力ボックス
        self.DC1PathEntry=customtkinter.CTkEntry(self,placeholder_text="DirPath")
        self.DC1PathEntry.grid(row=2,column=1,padx=10,pady=(10,0),sticky="ew",columnspan=7)
        self.DC1PathEntry.insert(0,self.dc1)
        #DC1パス選択ボタン
        self.DC1PathButton=customtkinter.CTkButton(self,text="フォルダ選択",command=lambda:sf.search_folder(self.DC1PathEntry))
        self.DC1PathButton.grid(row=2,column=8,padx=10,pady=(10,0),sticky="w")

        #AC1ラベル
        self.AC1Label=customtkinter.CTkLabel(self,text="AC1",font=(settings.FONT_TYPE,18))
        self.AC1Label.grid(row=3,column=0,padx=10,pady=(10,0),sticky="w")
        #AC1入力ボックス
        self.AC1PathEntry=customtkinter.CTkEntry(self,placeholder_text="DirPath")
        self.AC1PathEntry.grid(row=3,column=1,padx=10,pady=(10,0),sticky="ew",columnspan=7)
        self.AC1PathEntry.insert(0,self.ac1)
        #AC1パス選択ボタン
        self.AC1PathButton=customtkinter.CTkButton(self,text="フォルダ選択",command=lambda:sf.search_folder(self.AC1PathEntry))
        self.AC1PathButton.grid(row=3,column=8,padx=10,pady=(10,0),sticky="w")

        #AC2ラベル
        self.AC2Label=customtkinter.CTkLabel(self,text="AC2",font=(settings.FONT_TYPE,18))
        self.AC2Label.grid(row=4,column=0,padx=10,pady=(10,0),sticky="w")
        #ロット名入力ボックス
        self.AC2PathEntry=customtkinter.CTkEntry(self,placeholder_text="DirPath")
        self.AC2PathEntry.grid(row=4,column=1,padx=10,pady=(10,0),sticky="ew",columnspan=7)
        self.AC2PathEntry.insert(0,self.ac2)
        #DC2パス選択ボタン
        self.AC2PathButton=customtkinter.CTkButton(self,text="フォルダ選択",command=lambda:sf.search_folder(self.AC2PathEntry))
        self.AC2PathButton.grid(row=4,column=8,padx=10,pady=(10,0),sticky="w")

        #DC2ラベル
        self.DC2Label=customtkinter.CTkLabel(self,text="DC2",font=(settings.FONT_TYPE,18))
        self.DC2Label.grid(row=5,column=0,padx=10,pady=(10,0),sticky="w")
        #ロット名入力ボックス
        self.DC2PathEntry=customtkinter.CTkEntry(self,placeholder_text="DirPath")
        self.DC2PathEntry.grid(row=5,column=1,padx=10,pady=(10,0),sticky="ew",columnspan=7)
        self.DC2PathEntry.insert(0,self.dc2)
        #DC2パス選択ボタン
        self.DC2PathButton=customtkinter.CTkButton(self,text="フォルダ選択",command=lambda:sf.search_folder(self.DC2PathEntry))
        self.DC2PathButton.grid(row=5,column=8,padx=10,pady=(10,0),sticky="w")

        #表外観ラベル
        self.SurfaceLabel=customtkinter.CTkLabel(self,text="表面外観",font=(settings.FONT_TYPE,18))
        self.SurfaceLabel.grid(row=6,column=0,padx=10,pady=(10,0),sticky="w")
        #ロット名入力ボックス
        self.SurfacePathEntry=customtkinter.CTkEntry(self,placeholder_text="DirPath")
        self.SurfacePathEntry.grid(row=6,column=1,padx=10,pady=(10,0),sticky="ew",columnspan=7)
        self.SurfacePathEntry.insert(0,self.surf)
        #D表外観パス選択ボタン
        self.SurfacePathButton=customtkinter.CTkButton(self,text="フォルダ選択",command=lambda:sf.search_folder(self.SurfacePathEntry))
        self.SurfacePathButton.grid(row=6,column=8,padx=10,pady=(10,0),sticky="w")

        #裏外観ラベル
        self.BackLabel=customtkinter.CTkLabel(self,text="裏面外観",font=(settings.FONT_TYPE,18))
        self.BackLabel.grid(row=7,column=0,padx=10,pady=(10,0),sticky="w")
        #ロット名入力ボックス
        self.BackPathEntry=customtkinter.CTkEntry(self,placeholder_text="DirPath")
        self.BackPathEntry.grid(row=7,column=1,padx=10,pady=(10,0),sticky="ew",columnspan=7)
        self.BackPathEntry.insert(0,self.back)
        #裏外観パス選択ボタン
        self.BackPathButton=customtkinter.CTkButton(self,text="フォルダ選択",command=lambda:sf.search_folder(self.BackPathEntry))
        self.BackPathButton.grid(row=7,column=8,padx=10,pady=(10,0),sticky="w")

        #ULDラベル
        self.ULDLabel=customtkinter.CTkLabel(self,text="ULD(Tray)\nFTP関連",font=(settings.FONT_TYPE,16))
        self.ULDLabel.grid(row=8,column=0,padx=10,pady=(20,0),sticky="w",rowspan=2)
        #ULD IPラベル
        self.ULDIPLabel=customtkinter.CTkLabel(self,text="IP address")
        self.ULDIPLabel.grid(row=8,column=1,padx=10,pady=(20,0),sticky="w")
        #ULD IP入力ボックス
        self.ULDIPEntry=customtkinter.CTkEntry(self,placeholder_text="IP address")
        self.ULDIPEntry.grid(row=8,column=2,padx=10,pady=(20,0),sticky="w")
        self.ULDIPEntry.insert(0,self.ftp_ip)

        #ULD IDラベル
        self.ULDIdLabel=customtkinter.CTkLabel(self,text="ID")
        self.ULDIdLabel.grid(row=8,column=3,padx=10,pady=(20,0),sticky="w")
        #ULD ID入力ボックス
        self.ULDIdEntry=customtkinter.CTkEntry(self,placeholder_text="ID")
        self.ULDIdEntry.grid(row=8,column=4,padx=10,pady=(20,0),sticky="w")
        self.ULDIdEntry.insert(0,self.ftp_id)
        #ULD Passwordラベル
        self.ULDPWLabel=customtkinter.CTkLabel(self,text="PW")
        self.ULDPWLabel.grid(row=8,column=5,padx=10,pady=(20,0),sticky="w")
        #ULD Password入力ボックス
        self.ULDPWEntry=customtkinter.CTkEntry(self,placeholder_text="Password")
        self.ULDPWEntry.grid(row=8,column=6,padx=10,pady=(20,0),sticky="w")
        self.ULDPWEntry.insert(0,self.ftp_pw)
        #ULD Folder@FTPサーバーラベル
        self.ULDDirLabel=customtkinter.CTkLabel(self,text="Folder")
        self.ULDDirLabel.grid(row=9,column=1,padx=10,pady=(10,0),sticky="w")
        #ULD Folder@FTP入力ボックス
        self.ULDDirEntry=customtkinter.CTkEntry(self,placeholder_text="DirPath")
        self.ULDDirEntry.grid(row=9,column=2,padx=10,pady=(10,0),sticky="ew",columnspan=6)
        self.ULDDirEntry.insert(0,self.ftp_folder)

        #マージデータ出力先ラベル
        self.ResultLabel=customtkinter.CTkLabel(self,text="マージ出力先",font=(settings.FONT_TYPE,14))
        self.ResultLabel.grid(row=10,column=0,padx=10,pady=(10,0),sticky="w")
        #マージデータ出力先入力ボックス
        self.ResultPathEntry=customtkinter.CTkEntry(self,placeholder_text="選択したフォルダの中にATP工注名でフォルダを作成")
        self.ResultPathEntry.grid(row=10,column=1,padx=10,pady=(10,0),sticky="ew",columnspan=7)
        self.ResultPathEntry.insert(0,self.output)
        #マージデータ出力先選択ボタン
        self.ResultPathButton=customtkinter.CTkButton(self,text="フォルダ選択",command=lambda:sf.search_folder(self.ResultPathEntry))
        self.ResultPathButton.grid(row=10,column=8,padx=10,pady=(10,0),sticky="w")

        #生データコピー先ラベル
        self.OriginalDataLabel=customtkinter.CTkLabel(self,text="トレイデータコピー先",font=(settings.FONT_TYPE,13))
        self.OriginalDataLabel.grid(row=11,column=0,padx=10,pady=(10,0),sticky="w")
        #生データコピー先入力ボックス
        self.OriginalDataPathEntry=customtkinter.CTkEntry(self,placeholder_text="ここは使用しません")
        self.OriginalDataPathEntry.grid(row=11,column=1,padx=10,pady=(10,0),sticky="ew",columnspan=7)
        #生データコピー先選択ボタン
        self.OriginalDataPathButton=customtkinter.CTkButton(self,text="未使用")
        self.OriginalDataPathButton.grid(row=11,column=8,padx=10,pady=(10,0),sticky="w")
    
        #作業フォルダラベル
        self.TmpLabel=customtkinter.CTkLabel(self,text="一時作業フォルダ",font=(settings.FONT_TYPE,14))
        self.TmpLabel.grid(row=12,column=0,padx=10,pady=(10,0),sticky="w")
        #作業フォルダ入力ボックス
        self.TmpPathEntry=customtkinter.CTkEntry(self,placeholder_text="Result Dir")
        self.TmpPathEntry.grid(row=12,column=1,padx=10,pady=(10,0),sticky="ew",columnspan=7)
        self.TmpPathEntry.insert(0,self.tmp)
        #作業フォルダ選択ボタン
        self.TmpPathButton=customtkinter.CTkButton(self,text="フォルダ選択",command=lambda:sf.search_folder(self.TmpPathEntry))
        self.TmpPathButton.grid(row=12,column=8,padx=10,pady=(10,0),sticky="w")

        #testpatternラベル
        self.TestPatternLabel=customtkinter.CTkLabel(self,text="testpatternファイル",font=(settings.FONT_TYPE,14))
        self.TestPatternLabel.grid(row=13,column=0,padx=10,pady=(10,0),sticky="w")
        #作業フォルダ入力ボックス
        self.TestPatternPathEntry=customtkinter.CTkEntry(self,placeholder_text="TestPattern File")
        self.TestPatternPathEntry.grid(row=13,column=1,padx=10,pady=(10,0),sticky="ew",columnspan=7)
        self.TestPatternPathEntry.insert(0,self.testpattern)
        #作業フォルダ選択ボタン
        self.TestPatternPathButton=customtkinter.CTkButton(self,text="ファイル選択",command=lambda:sf.search_file(self.TestPatternPathEntry),fg_color="LightSkyBlue")
        self.TestPatternPathButton.grid(row=13,column=8,padx=10,pady=(10,0),sticky="w")

        #レシピフォルダラベル
        self.RecipeLabel=customtkinter.CTkLabel(self,text="レシピ(TBL)フォルダ",font=(settings.FONT_TYPE,13))
        self.RecipeLabel.grid(row=14,column=0,padx=10,pady=(10,0),sticky="w")
        #作業フォルダ入力ボックス
        self.RecipePathEntry=customtkinter.CTkEntry(self,placeholder_text="Recipe Dir")
        self.RecipePathEntry.grid(row=14,column=1,padx=10,pady=(10,0),sticky="ew",columnspan=7)
        self.RecipePathEntry.insert(0,self.recipe)
        #作業フォルダ選択ボタン
        self.RecipePathButton=customtkinter.CTkButton(self,text="フォルダ選択",command=lambda:sf.search_folder(self.RecipePathEntry))
        self.RecipePathButton.grid(row=14,column=8,padx=10,pady=(10,0),sticky="w")

#スクロール可能なフレーム
class BaseFrame(customtkinter.CTkScrollableFrame):
    def __init__(self,master,**kwargs):
        super().__init__(master,**kwargs)

#レシピ表示用フレーム BaseFrameの中に入れる
class RecipeFrame(customtkinter.CTkFrame):
    def __init__(self,master):
        super().__init__(master)

#レシピを追加するためのFrame。RecipeWindowの一番下に付ける
class AddRecipeFrame(customtkinter.CTkFrame):
    def __init__(self,master):
        super().__init__(master)
        self.width=880
        w=85
        x=5
        label=customtkinter.CTkLabel(self,text="レシピ名",font=("meiryo",15))
        label.grid(row=0,column=0,sticky="ew",padx=(x,x))
        label=customtkinter.CTkLabel(self,text="DC1",font=("meiryo",15))
        label.grid(row=0,column=1,sticky="w",padx=(x,x))
        label=customtkinter.CTkLabel(self,text="AC1",font=("meiryo",15))
        label.grid(row=0,column=2,sticky="w",padx=(x,x))
        label=customtkinter.CTkLabel(self,text="AC2",font=("meiryo",15))
        label.grid(row=0,column=3,sticky="w",padx=(x,x))
        label=customtkinter.CTkLabel(self,text="DC2",font=("meiryo",15))
        label.grid(row=0,column=4,sticky="w",padx=(x,x))
        label=customtkinter.CTkLabel(self,text="表外観",font=("meiryo",15))
        label.grid(row=0,column=5,sticky="w",padx=(x,x))
        label=customtkinter.CTkLabel(self,text="裏外観",font=("meiryo",15))
        label.grid(row=0,column=6,sticky="w",padx=(x,x))

        self.RecipeNameEntry=customtkinter.CTkEntry(self,font=("meiryo",15),width=200)
        self.RecipeNameEntry.grid(row=1,column=0,sticky="ew",padx=(x,x),pady=(0,10))
        self.DC1Combo=customtkinter.CTkComboBox(self,values=["-","test","pass"],font=("meiryo",15),width=w)
        self.DC1Combo.grid(row=1,column=1,sticky="w",padx=(x,x),pady=(0,10))
        self.AC1Combo=customtkinter.CTkComboBox(self,values=["-","test","pass"],font=("meiryo",15),width=w)
        self.AC1Combo.grid(row=1,column=2,sticky="w",padx=(x,x),pady=(0,10))
        self.AC2Combo=customtkinter.CTkComboBox(self,values=["-","test","pass"],font=("meiryo",15),width=w)
        self.AC2Combo.grid(row=1,column=3,sticky="w",padx=(x,x),pady=(0,10))
        self.DC2Combo=customtkinter.CTkComboBox(self,values=["-","test","pass"],font=("meiryo",15),width=w)
        self.DC2Combo.grid(row=1,column=4,sticky="w",padx=(x,x),pady=(0,10))
        self.SurfCombo=customtkinter.CTkComboBox(self,values=["-","test","pass"],font=("meiryo",15),width=w)
        self.SurfCombo.grid(row=1,column=5,sticky="w",padx=(x,x),pady=(0,10))
        self.BackCombo=customtkinter.CTkComboBox(self,values=["-","test","pass"],font=("meiryo",15),width=w)
        self.BackCombo.grid(row=1,column=6,sticky="w",padx=(x,x),pady=(0,10))

        self.AddButton=customtkinter.CTkButton(self,text="追加",font=("meiryo",15),command=self.create_recipe,width=100)
        self.AddButton.grid(row=1,column=7,padx=(0,10),pady=(0,10),rowspan=2)

    def create_recipe(self):
        #json更新して再度RecipeWindowを開く
        #1.update recipe.json
        lis=[]
        recipe_name=self.RecipeNameEntry.get()
        lis.append(self.DC1Combo.get())
        lis.append(self.AC1Combo.get())
        lis.append(self.AC2Combo.get())
        lis.append(self.DC2Combo.get())
        lis.append(self.SurfCombo.get())
        lis.append(self.BackCombo.get())

        if "-" in lis or recipe_name=="":
            print("まだ設定されていない項目があります")
            return

        #json読込
        json_file=open("recipe.json","r")
        recipe_dict=json.load(json_file)
        json_file.close()
        #dict更新
        if not len(recipe_dict) ==0:
            add_key=str(int(list(recipe_dict.keys())[-1])+1) #現在のキーを+1した値
        else:
            add_key=str(1)
        recipe_dict[add_key]={
            "TYPE":recipe_name,
            "DC1":lis[0],
            "AC1":lis[1],
            "AC2":lis[2],
            "DC2":lis[3],
            "SURF":lis[4],
            "BACK":lis[5],
        }
        #json書き出し
        json_file=open("recipe.json","w")
        json.dump(recipe_dict,json_file,ensure_ascii=False)
        json_file.close()

        #このレシピウインドウを削除
        self.master.destroy()

        #masterofmasterをmasterにしたレシピウインドウ(RecipeWindow)を再度読み込む
        recipe_window=RecipeWindow(self.master.master)
        recipe_window.attributes("-topmost",True)

#レシピ設定ウインドウ
class RecipeWindow(customtkinter.CTkToplevel):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.geometry("920x520")
        self.title("レシピ設定")

        #レシピのjsonを読み込む
        json_file=open("recipe.json","r")
        recipe_dict=json.load(json_file)
        json_file.close()

        #まずスクロール可能なフレームを用意して、そこに各レシピのフレームを入れていく
        self.base_frame=BaseFrame(master=self,width=880,height=400)
        self.base_frame.grid(row=0,column=0,padx=(10,10),pady=(10,10))
        w=80
        y=10
        label=customtkinter.CTkLabel(self.base_frame,text="No",font=("meiryo",15),width=w)
        label.grid(row=0,column=0,sticky="w")
        label=customtkinter.CTkLabel(self.base_frame,text="レシピ名",font=("meiryo",15),width=150)
        label.grid(row=0,column=1,sticky="w")
        label=customtkinter.CTkLabel(self.base_frame,text="DC1",font=("meiryo",15),width=w)
        label.grid(row=0,column=2,sticky="w")
        label=customtkinter.CTkLabel(self.base_frame,text="AC1",font=("meiryo",15),width=w)
        label.grid(row=0,column=3,sticky="w")
        label=customtkinter.CTkLabel(self.base_frame,text="AC2",font=("meiryo",15),width=w)
        label.grid(row=0,column=4,sticky="w")
        label=customtkinter.CTkLabel(self.base_frame,text="DC2",font=("meiryo",15),width=w)
        label.grid(row=0,column=5,sticky="w")
        label=customtkinter.CTkLabel(self.base_frame,text="表外観",font=("meiryo",15),width=w)
        label.grid(row=0,column=6,sticky="w")
        label=customtkinter.CTkLabel(self.base_frame,text="裏外観",font=("meiryo",15),width=w)
        label.grid(row=0,column=7,sticky="w")

        #recipeを行ごとにスクロールフレームに入れる
        for (i,key) in enumerate(recipe_dict):
            num=key
            lotno=recipe_dict[key]["TYPE"]
            dc1=recipe_dict[key]["DC1"]
            ac1=recipe_dict[key]["AC1"]
            ac2=recipe_dict[key]["AC2"]
            dc2=recipe_dict[key]["DC2"]
            surf=recipe_dict[key]["SURF"]
            back=recipe_dict[key]["BACK"]

            label=customtkinter.CTkLabel(self.base_frame,text=num,font=("meiryo",15),width=w)
            label.grid(row=i+1,column=0,sticky="w",pady=(y,y))
            label=customtkinter.CTkLabel(self.base_frame,text=lotno,font=("meiryo",15),width=150)
            label.grid(row=i+1,column=1,sticky="w",pady=(y,y))
            label=customtkinter.CTkLabel(self.base_frame,text=dc1,font=("meiryo",15),width=w)
            label.grid(row=i+1,column=2,sticky="w",pady=(y,y))
            label=customtkinter.CTkLabel(self.base_frame,text=ac1,font=("meiryo",15),width=w)
            label.grid(row=i+1,column=3,sticky="w",pady=(y,y))
            label=customtkinter.CTkLabel(self.base_frame,text=ac2,font=("meiryo",15),width=w)
            label.grid(row=i+1,column=4,sticky="w",pady=(y,y))
            label=customtkinter.CTkLabel(self.base_frame,text=dc2,font=("meiryo",15),width=w)
            label.grid(row=i+1,column=5,sticky="w",pady=(y,y))
            label=customtkinter.CTkLabel(self.base_frame,text=surf,font=("meiryo",15),width=w)
            label.grid(row=i+1,column=6,sticky="w",pady=(y,y))
            label=customtkinter.CTkLabel(self.base_frame,text=back,font=("meiryo",15),width=w)
            label.grid(row=i+1,column=7,sticky="w",pady=(y,y))

            self.DeleteButton=customtkinter.CTkButton(self.base_frame,text="削除",font=("meiryo",15),command=lambda:self.delete_row(key),width=100,fg_color="red")
            self.DeleteButton.grid(row=i+1,column=8,padx=(10,10))

        #スクロールバーフレームの下にレシピ追加用のフレームを置く
        self.addFrame=AddRecipeFrame(self)
        self.addFrame.grid(row=1,column=0,padx=(10,10),pady=(0,30))

    #行を消す
    def delete_row(self,num):
        #keyがnumのjsonを消して、windowを再度読み込む
        #json読込
        json_file=open("recipe.json","r")
        recipe_dict=json.load(json_file)
        json_file.close()
        #dict更新
        recipe_dict.pop(num)
        new_dict={}
        for (i,key) in enumerate(recipe_dict):
            new_key=str(i+1)
            new_dict[new_key]=recipe_dict[key]
        #json更新
        json_file=open("recipe.json","w")
        json.dump(recipe_dict,json_file,ensure_ascii=False)
        json_file.close()

        #windowを閉じる
        self.destroy()

        #masterofmasterをmasterにしたレシピウインドウ(RecipeWindow)を再度読み込む
        recipe_window=RecipeWindow(self.master)
        recipe_window.attributes("-topmost",True)




