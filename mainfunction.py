"""
メイン処理用のモジュール
"""
import os
import shutil
import settings
import glob
from ftplib import FTP
from tkinter import messagebox
import datamerge
import re
import time

#ログ出力用の関数
# ログメッセージの記録関数
logger=settings.logger
def log_file_message(message, level='info'):
    if level == 'info':
        logger.info(message)
    elif level == 'warning':
        logger.warning(message)
    elif level == 'error':
        logger.error(message)
    else:
        logger.debug(message)

#エラー時のポップアップ表示
def error_popup(message):
    messagebox.showinfo("エラー",message)
    return

#エラー時にtextboxの内容を保存する
def textbox_to_log(text):
        output_text="ソフトログ\n"+"*"*100+"\n"+text+"*"*100+"\n"
        log_file_message(output_text,"error")

#ftp接続してダウンロード
def ftp_download(lotno,hostname,username,password,upload_src_path,copy_to_path):
    # FTP接続/アップロード
    IP=hostname
    ID=username
    PW=password
    DIR=upload_src_path
    LOTNO=lotno
    LOCAL_DIR=copy_to_path
    tray_data_list=[]

    try:
        #元コード
        if IP=="127.0.0.1":
            ftp=FTP()
            ftp.connect(IP,2121)
        else:
            ftp=FTP(IP,timeout=5)

    except:
        error_popup("FTP接続に失敗しました")
        return False,"","",[]
    
    try:
        ftp.login(ID,PW)
    except:
        error_popup("FTPのログインに失敗しました")
        return False,"","",[]

    try:
        ftp.cwd(DIR+"/"+LOTNO+"/")
    except:
        error_popup("FTPのフォルダ移動に失敗しました")
        return False,"","",[]

    files=ftp.nlst(".")
    return_path=""
    return_path_2=""
    for file in files:
        filename=os.path.basename(file)
        tray_data_list.append(LOCAL_DIR+"/"+filename)
        if "_ARRAY.csv" in filename:
            return_path=LOCAL_DIR+"/"+filename 
        elif "_summary.csv" in filename:
            return_path_2=LOCAL_DIR+"/"+filename

        with open(LOCAL_DIR+"/"+filename,"wb") as f:
            ftp.retrbinary("RETR %s" % file,f.write)

    return True,return_path,return_path_2,tray_data_list

#メインウインドウの各エントリーからアドレス読込
def read_entry(app):
    dict={
        "MACHINE_NAME":"",
        "TYPE":"",
        "LOT":"", #ATP工注
        "WPLOT":"", #WP工注
        "DC1":"",
        "AC1":"",
        "AC2":"",
        "DC2":"",
        "SURF":"",
        "BACK":"",
        "FTP":{
            "IP":"",
            "PORT":"",
            "ID":"",
            "PW":"",
            "FOLDER":"",
        },
        "OUTPUT":"",
        "COPY":"",
        "TMP":"",
        "TESTPATTERN":"",
        "RECIPE":"",
    }

    #装置名取得
    dict["MACHINE_NAME"]=app.address_dict["MACHINE_NAME"]

    #type_name,lot_name,流動回数取得
    type_name=app.left_frame.TypeNameEntry.get()
    if type_name=="":
        app.left_frame.log_message("機種名が入力されていません")
        return dict,"機種名"
    else:
        dict["TYPE"]=type_name

    lot_name=app.left_frame.LotNameEntry.get()
    if lot_name=="":
        app.left_frame.log_message("ロット名が入力されていません")
        return dict,"ロット名"
    else:
        dict["LOT"]=lot_name

    #各測定のパス取得
    dc1=app.right_frame.DC1PathEntry.get()
    if dc1=="":
        app.left_frame.log_message("DC1のパスが入力されていません")
        return dict,"DC1"
    else:
        dict["DC1"]=dc1

    ac1=app.right_frame.AC1PathEntry.get()
    if ac1=="":
        app.left_frame.log_message("AC1のパスが入力されていません")
        return dict,"AC1"
    else:
        dict["AC1"]=ac1

    ac2=app.right_frame.AC2PathEntry.get()
    if ac2=="":
        app.left_frame.log_message("AC2のパスが入力されていません")
        return dict,"AC2"
    else:
        dict["AC2"]=ac2

    dc2=app.right_frame.DC2PathEntry.get()
    if dc2=="":
        app.left_frame.log_message("DC2のパスが入力されていません")
        return dict,"DC2"
    else:
        dict["DC2"]=dc2

    surf=app.right_frame.SurfacePathEntry.get()
    if surf=="":
        app.left_frame.log_message("表面外観のパスが入力されていません")
        return dict,"表面外観"
    else:
        dict["SURF"]=surf

    back=app.right_frame.BackPathEntry.get()
    if back=="":
        app.left_frame.log_message("裏面外観のパスが入力されていません")
        return dict,"裏面外観"
    else:
        dict["BACK"]=back

    #FTP関係
    ip=app.right_frame.ULDIPEntry.get()
    if ip=="":
        app.left_frame.log_message("FTP_IPが入力されていません")
        return dict,"FTP_IP"
    else:
        dict["FTP"]["IP"]=ip

    id=app.right_frame.ULDIdEntry.get()
    if id=="":
        app.left_frame.log_message("FTP_IDが入力されていません")
        return dict,"FTP_ID"
    else:
        dict["FTP"]["ID"]=id

    pw=app.right_frame.ULDPWEntry.get()
    if pw=="":
        app.left_frame.log_message("FTP_PWが入力されていません")
        return dict,"FTP_PW"
    else:
        dict["FTP"]["PW"]=pw

    folder=app.right_frame.ULDDirEntry.get()
    if folder=="":
        app.left_frame.log_message("FTP_FOLDERが入力されていません")
        return dict,"FTP_FOLDER"
    else:
        dict["FTP"]["FOLDER"]=folder

    output=app.right_frame.ResultPathEntry.get()
    if output=="":
        app.left_frame.log_message("結果出力のパスが入力されていません")
        return dict,"結果出力"
    else:
        dict["OUTPUT"]=output

    #トレイデータのコピーは一旦無効    
    #copyto=app.right_frame.OriginalDataPathEntry.get()
    #if copyto=="":
    #    app.left_frame.log_message("データコピー先のパスが入力されていません")
    #    return dict,"トレイデータコピー先"
    #else:
    #    dict["COPY"]=copyto

    tmp=app.right_frame.TmpPathEntry.get()
    if tmp=="":
        app.left_frame.log_message("一時作業のパスが入力されていません")
        return dict,"一時作業場所"
    else:
        dict["TMP"]=tmp

    testpattern=app.right_frame.TestPatternPathEntry.get()
    if testpattern=="":
        app.left_frame.log_message("testpatternファイルのパスが入力されていません")
        return dict,"testpattern"
    else:
        dict["TESTPATTERN"]=testpattern

    recipe=app.right_frame.RecipePathEntry.get()
    if recipe=="":
        app.left_frame.log_message("TBLファイルのパスが入力されていません")
        return dict,"TBL"
    else:
        dict["RECIPE"]=recipe

    #各result取得
    return dict,True

#レシピをロードする
#testpatternファイルと.TBLファイルの読み込みをここで一気に実施する
def load_recipe(app,address_dict):
    recipe_dict={}

    #TBLファイルを読み込んでレシピ名取得 
    tbl_file_path=address_dict["RECIPE"]+"/"+address_dict["TYPE"]+".TBL"
    if not os.path.exists(tbl_file_path):
        app.left_frame.log_message("TBLファイルが存在しません\n")
        return 0,"TBLファイルが存在しません"
    else:
        tbl_file=open(tbl_file_path)
        recipe_dict["DC1"]=tbl_file.readline().replace("\n","")
        recipe_dict["AC1"]=tbl_file.readline().replace("\n","")
        recipe_dict["AC2"]=tbl_file.readline().replace("\n","")
        recipe_dict["DC2"]=tbl_file.readline().replace("\n","")
        recipe_dict["SURF"]=True
        recipe_dict["BACK"]=True
        tbl_file.close()

    #testpatternファイルを読み込んでTESTの実施有無を取得
    testpattern_file_path=address_dict["TESTPATTERN"]
    if not os.path.exists(testpattern_file_path):
        app.left_frame.log_message("testpatternファイルが存在しません\n")
        return 0,"testpatternファイルが存在しません"
    else:
        testpattern_file=open(testpattern_file_path,"r")
        testpattern_line=testpattern_file.readline()
        n=0
        flag=False
        while testpattern_line:
            if n>0:
                data=testpattern_line.replace("\n","").split(",")
                if address_dict["TYPE"]==data[0] and len(data)>=5:
                    flag=True
                    for i,j in zip(data[1:5],["DC1","AC1","AC2","DC2"]):
                        if i=="":
                            recipe_dict[j]=""
                elif address_dict["TYPE"]==data[0] and len(data)==4:
                    flag=True
                    recipe_dict["DC2"]=""
                    for i,j in zip(data[1:],["DC1","AC1","AC2"]):
                        if i=="":
                            recipe_dict[j]=""
                elif address_dict["TYPE"]==data[0] and len(data)==3:
                    flag=True
                    recipe_dict["AC2"]=""
                    recipe_dict["DC2"]=""
                    for i,j in zip(data[1:],["DC1","AC1"]):
                        if i=="":
                            recipe_dict[j]=""
                elif address_dict["TYPE"]==data[0] and len(data)==2:
                    flag=True
                    recipe_dict["DC1"]=data[1]
                    recipe_dict["AC1"]=""
                    recipe_dict["AC2"]=""
                    recipe_dict["DC2"]=""
                elif address_dict["TYPE"]==data[0] and len(data)==1:
                    flag=True
                    recipe_dict["DC1"]=""
                    recipe_dict["AC1"]=""
                    recipe_dict["AC2"]=""
                    recipe_dict["DC2"]=""
                else:
                    pass

            testpattern_line=testpattern_file.readline()
            n=n+1

    if flag==False:
        app.left_frame.log_message("testpatternファイルに機種名が存在しませんでした\n")
        return 0,"testpatternファイルに機種名が存在しません"

    return recipe_dict,True

#フォルダが存在することを確認
def check_address(app,address_dict):

    for key in address_dict:
        if key=="TYPE" or key=="LOT" or key=="FTP" or key=="WPLOT" or key=="MACHINE_NAME" or key=="COPY":
            continue
        path=address_dict[key]
        if os.path.exists(path):
            pass
        else:
            app.left_frame.log_message("{}の設定フォルダが存在しません\n".format(key))
            return key

    return True

#データを一時作業フォルダにコピー
def data_copy(app,address_dict,recipe):

    lot_name=address_dict["LOT"]
    copy_to_dir=address_dict["TMP"]
    merge_data_path={}
    tray_data_list=[]
    surf_recipe=""
    back_recipe=""

    #FTPサーバーからのDLを実施
    app.left_frame.log_message("FTPサーバーからのダウンロードを開始")
    if settings.DEBUG==False: #FTP本番モード
        error,path,path2,tray_data_list=ftp_download(lot_name,address_dict["FTP"]["IP"],address_dict["FTP"]["ID"],address_dict["FTP"]["PW"],address_dict["FTP"]["FOLDER"],copy_to_dir)
        if not error:
            app.left_frame.log_message("FTP接続に失敗しました")
            return "FTP接続に失敗しました",merge_data_path,tray_data_list,surf_recipe,back_recipe
        elif path=="":
            return "FTP接続しましたがArrayファイルが見つかりませんでした",merge_data_path,tray_data_list,surf_recipe,back_recipe
        else:
            merge_data_path["TRAY"]=path
            if path2!="":
                merge_data_path["SUMMARY"]=path2
    else: #FTPデバッグモード：ローカルのみ
        folder=address_dict["FTP"]["FOLDER"]+"/"+address_dict["LOT"]+"/*"
        file_list=glob.glob(folder)
        if len(file_list)==0:
            app.left_frame.log_message("FTPのresultファイルが存在しませんでした")
            return "FTPサーバーの中にフォルダが見つかりませんでした",merge_data_path,tray_data_list,surf_recipe,back_recipe
        for f in file_list:
            file_name=os.path.basename(f) #パスからファイル名だけ取り出し
            copy_to_path=copy_to_dir+"/"+file_name
            tray_data_list.append(copy_to_path)
            try:
                shutil.copy(f,copy_to_path)
                if "_ARRAY.csv" in copy_to_path:
                    merge_data_path["TRAY"]=copy_to_path
                elif "_summary.csv" in copy_to_path:
                    merge_data_path["SUMMARY"]=copy_to_path
            except:
                app.left_frame.log_message("FTPのresultファイルのコピーに失敗しました")
                return "FTPサーバーからのデータダウンロードに失敗しました",merge_data_path,tray_data_list,surf_recipe,back_recipe

    app.left_frame.log_message("FTPサーバーからのダウンロードが完了しました")

    for key in recipe:
        if recipe[key]!="": #recipe名が空文字の場合はその測定のデータを参照・マージしない
            app.left_frame.log_message("{}ファイルのダウンロードを開始".format(key))
            if key=="DC1" or key=="DC2":
                copy_from_path=address_dict[key]+"/"+settings.FILENAME_DICT[key].replace("%LOT%",lot_name)
                copy_to_path=copy_to_dir+"/"+os.path.basename(copy_from_path)
            elif (key=="SURF" or key=="BACK") and settings.INSP_TYPE=="FILE": #レシピ名を取得するようにする
                #entry記載のパスの下にロット名の階層が入る
                copy_from_path=address_dict[key]+"/"+settings.FILENAME_DICT[key].replace("%LOT%",lot_name)
                copy_to_path=copy_to_dir+"/"+os.path.basename(copy_from_path)
                if not os.path.exists(copy_from_path) and key=="SURF":
                    if messagebox.askokcancel("確認","表面外観検査のresultファイルが見つかりません。\nマージを継続しますか？"):
                        continue
                    else:
                        app.left_frame.log_message("表面検査のresultファイルが無いため処理を終了します")
                        return "表面検査のresultファイルが見つかりません",merge_data_path,tray_data_list,surf_recipe,back_recipe
                elif not os.path.exists(copy_from_path) and key=="BACK":
                    if messagebox.askokcancel("確認","裏面外観検査のresultファイルが見つかりません。\nマージを継続しますか？"):
                        continue
                    else:
                        app.left_frame.log_message("裏面検査のresultファイルが無いため処理を終了します")
                        return "裏面検査のresultファイルが見つかりません",merge_data_path,tray_data_list,surf_recipe,back_recipe
                elif os.path.exists(copy_from_path) and key=="SURF": #レシピ名を取得
                    try:
                        surf_recipe=os.path.basename(glob.glob(address_dict[key]+"/"+lot_name+"/pkg_*.csv")[0]).split(".")[0].split("_")[1]
                    except:
                        surf_recipe=""
                elif os.path.exists(copy_from_path) and key=="BACK": #レシピ名を取得
                    try:
                        back_recipe=os.path.basename(glob.glob(address_dict[key]+"/"+lot_name+"/pkg_*.csv")[0]).split(".")[0].split("_")[1]
                    except:
                        back_recipe=""

            elif (key=="SURF" or key=="BACK") and settings.INSP_TYPE=="FOLDER":
                #address_dict[SURF or BACK]直下にロットNoが含まれるフォルダを抽出する
                result_dir=address_dict[key]+"/"
                lot_dir_list=[f for f in os.listdir(result_dir) if os.path.isdir(os.path.join(result_dir,f))] #外観結果パスのフォルダ一覧取得
                #target_dir=[dir for dir in lot_dir_list if lot_name in dir] #ロット番号が含まれるフォルダ名を取得
                """target_dirの検索方法を変更 ver1.4.0"""
                pattern = r'^' + re.escape(lot_name) + r'(_\d{2})?$' #フォルダを抽出するための正規表現
                target_dir=[dir for dir in lot_dir_list if re.match(pattern,dir)] #フォルダ名がlot_nameかlot_name_XXの形式のものだけを抽出

                if len(target_dir)==0 and key=="SURF": #ロット番号が含まれるフォルダが見つからなかったときの処理
                    if messagebox.askokcancel("確認","表面外観検査のresultファイルが見つかりません。\nマージを継続しますか？"):
                        continue
                    else:
                        app.left_frame.log_message("表面検査のresultファイルが無いため処理を終了します")
                        return "表面検査のresultファイルが見つかりません",merge_data_path,tray_data_list,surf_recipe,back_recipe
                elif len(target_dir)==0 and key=="BACK":
                    if messagebox.askokcancel("確認","裏面外観検査のresultファイルが見つかりません。\nマージを継続しますか？"):
                        continue
                    else:
                        app.left_frame.log_message("裏面検査のresultファイルが無いため処理を終了します")
                copy_from_path=[]
                copy_to_path=[]
                target_dir.sort() #target_dirを[lotno,lotno_00,lotno_01...]の順に並び替える
                for i,dir in enumerate(target_dir):
                    insp_lot_no=dir #フォルダ名をlot名としてresultファイル名をつける
                    copy_from_path.append(address_dict[key]+"/"+dir+"/"+settings.FILENAME_DICT[key+"2"].replace("%LOT%",lot_name))
                    copy_to_path.append(copy_to_dir+"/"+settings.FILENAME_DICT[key+"2"].replace("%LOT%",insp_lot_no))
                    if i==0 and key=="SURF": #レシピ名を取得
                        try:
                            surf_recipe=os.path.basename(glob.glob(address_dict[key]+"/"+dir+"/pkg_*.csv")[0]).split(".")[0].split("_")[1]
                        except:
                            surf_recipe=""
                    elif i==0 and key=="BACK":#レシピ名を取得
                        try:
                            back_recipe=os.path.basename(glob.glob(address_dict[key]+"/"+dir+"/pkg_*.csv")[0]).split(".")[0].split("_")[1]
                        except:
                            back_recipe=""
            elif key=="AC1" or key=="AC2":
                #ACはフォルダ内でロット番号の名前を探す。複数あった場合はフラグを立てる
                file_list=glob.glob(address_dict[key]+"/"+settings.FILENAME_DICT[key].replace("%LOT%",lot_name))
                if len(file_list)>1:
                    app.left_frame.log_message("{}のresultファイルが複数存在します".format(key))
                    return f"{key}のresultファイルが複数存在します",merge_data_path,tray_data_list,surf_recipe,back_recipe
                elif len(file_list)==0:
                    app.left_frame.log_message("{}のresultファイルが存在しません".format(key))
                    return f"{key}のresultファイルが見つかりません",merge_data_path,tray_data_list,surf_recipe,back_recipe
                else:
                    copy_from_path=file_list[0]
                    copy_to_path=copy_to_dir+"/"+os.path.basename(file_list[0])

            #ファイルのパスチェック
            #外観検査はフォルダだけあって、中身のresultデータがない時は異常になる
            if type(copy_from_path) is str and not os.path.exists(copy_from_path):
                app.left_frame.log_message("{}のresultファイルが存在しませんでした".format(key))
                return f"{key}のresultファイルが見つかりません",merge_data_path,tray_data_list,surf_recipe,back_recipe
            elif type(copy_from_path) is list:
                for path in copy_from_path:
                    if not os.path.exists(path):
                        app.left_frame.log_message("{}のresultファイルが存在しませんでした".format(key))
                        return f"{path}が見つかりません",merge_data_path,tray_data_list,surf_recipe,back_recipe
            
            #コピー実施
            if type(copy_from_path) is str:
                try:
                    shutil.copy(copy_from_path,copy_to_path)
                    app.left_frame.log_message("{}ファイルのダウンロード完了".format(key))
                    merge_data_path[key]=copy_to_path
                except:
                    app.left_frame.log_message("{}のresultファイルのコピーに失敗しました".format(key))
                    return f"{key}のresultファイルコピーに失敗しました",merge_data_path,tray_data_list,surf_recipe,back_recipe
            else: #pathが複数の場合(外観)
                try:
                    merge_data_path[key]=[]
                    for i,path in enumerate(copy_from_path):
                        shutil.copy(path,copy_to_path[i])
                        app.left_frame.log_message("{}ファイルのダウンロード完了".format(path))
                        merge_data_path[key].append(copy_to_path[i])
                except:
                    app.left_frame.log_message("{}のresultファイルのコピーに失敗しました".format(key))
        
    return True,merge_data_path,tray_data_list,surf_recipe,back_recipe

#データをアップロード
def data_upload(app,address_dict,tray_data_list):
    #マージデータをアップロード
    copy_to_base_path=address_dict["OUTPUT"]
    copy_from_base_path=address_dict["TMP"]
    lotno=address_dict["LOT"]
    #tmpフォルダのファイル一覧取得
    file_path_list=glob.glob(copy_from_base_path+"/*")

    #移動先のフォルダを作成もしすでに存在すればエラーを出して止める
    #ver1.4.0->すでにAT工注のフォルダがあった場合、元のフォルダをリネームするようにする
    if os.path.exists(copy_to_base_path+"/"+lotno):
        #error_popup("マージデータの出力先にすでに同一工注のフォルダが存在します")
        #return False
        folder_num_list=[]
        flag=True
        n=1
        while flag:
            folder_path=copy_to_base_path+"/"+lotno+"-"+str(n)
            if not os.path.exists(folder_path):
                flag=False
            else:
                n=n+1
        
        #すでにある/lotno/のフォルダを/lotno-str(n)/にrenameする
        try:
            os.rename(copy_to_base_path+"/"+lotno,copy_to_base_path+"/"+lotno+"-"+str(n))
        except:
            app.left_frame.log_message(f"フォルダのリネームに失敗しました.")
            return False

        #新規に出力用フォルダ作成
        os.mkdir(copy_to_base_path+"/"+lotno)
        os.mkdir(copy_to_base_path+"/"+lotno+"/MEAS/")
    else:
        os.mkdir(copy_to_base_path+"/"+lotno)
        os.mkdir(copy_to_base_path+"/"+lotno+"/MEAS/")

    tray_name_list=[os.path.basename(x) for x in tray_data_list] #tray_data_listからファイル名だけ取り出したリスト

    for path in file_path_list:
        if "_ALL.csv" in path:
            copy_from_path=path
            copy_to_path=copy_to_base_path+"/"+lotno+"/"+os.path.basename(copy_from_path)
            shutil.copy(copy_from_path,copy_to_path)
            app.left_frame.log_message("{}を{}へコピーしました".format(copy_from_path,copy_to_path))
        else:
            #ここではトレイデータは_ARRAY.csvだけアップロードする
            copy_from_path=path
            copy_to_path=copy_to_base_path+"/"+lotno+"/MEAS/"+os.path.basename(copy_from_path)
            if "_ARRAY.csv" in os.path.basename(copy_from_path) or os.path.basename(copy_from_path) not in tray_name_list:
                shutil.copy(copy_from_path,copy_to_path)
                app.left_frame.log_message("{}を{}へコピーしました".format(copy_from_path,copy_to_path))
    
    copy_to_base_path=address_dict["COPY"]

    #トレイデータをトレイデータコピー先に移動
    if settings.TRAYDATACOPY:
        if os.path.exists(copy_to_base_path+"/"+lotno):
            error_popup("トレイデータの出力先にすでに同一工注のフォルダが存在します")
            return False
        else:
            os.mkdir(copy_to_base_path+"/"+lotno)

        for tray_data in tray_data_list:
            copy_to_path=copy_to_base_path+"/"+lotno+"/"+os.path.basename(tray_data)
            shutil.copy(tray_data,copy_to_path)

        app.left_frame.log_message("トレイデータをアプロードしました")
    return True

#メイン処理
def start_main(app):

    #各エントリーのパラメータを取得
    app.left_frame.log_message("各エントリーの読み込みを開始します")
    address_dict,error=read_entry(app)
    if error==True:
        app.left_frame.log_message("各エントリーの読み込みが完了しました")
    else:
        app.left_frame.log_message("処理を中断します")
        error_popup(f"エントリー:{error}の設定にミスがあります")
        log_file_message(f"エントリー:{error}の設定にミスがあります","error")
        #log_messageに出力した内容を全てlog_fileに出力
        time.sleep(0.1)
        textbox_to_log(app.left_frame.LoggingTextBox.get("1.0","end-1c"))
        app.left_frame.MainStartButton.configure(state="normal")
        return

    #フォルダの存在チェック
    app.left_frame.log_message("各resultフォルダが存在していることを確認します")
    error=check_address(app,address_dict)
    if error==True:
        app.left_frame.log_message("各フォルダが存在することを確認しました")
    else:
        app.left_frame.log_message("処理を中断します")
        error_popup(f"{error}のフォルダが見つかりませんでした")
        log_file_message(f"{error}のフォルダが見つかりませんでした","error")
        #log_messageに出力した内容を全てlog_fileに出力
        time.sleep(0.1)
        textbox_to_log(app.left_frame.LoggingTextBox.get("1.0","end-1c"))
        app.left_frame.MainStartButton.configure(state="normal")
        return
    
    log_file_message("{} 処理を開始します".format(address_dict["LOT"]))
    #recipeをロードする
    app.left_frame.log_message("レシピ読み込みを実施します")
    recipe_dict,error=load_recipe(app,address_dict)
    if error==True:
        app.left_frame.log_message("レシピ読み込みが完了しました")
    else:
        app.left_frame.log_message("処理を中断します")
        error_popup(f"{error}")
        log_file_message("レシピ読み込みに失敗しました","error")
        #log_messageに出力した内容を全てlog_fileに出力
        time.sleep(0.1)
        textbox_to_log(app.left_frame.LoggingTextBox.get("1.0","end-1c"))
        app.left_frame.MainStartButton.configure(state="normal")
        return

    #tmpファイルの中身をクリア(直書き)
    app.left_frame.log_message("一時作業フォルダの中身を削除します")
    dir=address_dict["TMP"]
    for f in os.listdir(dir):
        try:
            os.remove(os.path.join(dir,f))
            app.left_frame.log_message("{}を削除しました".format(f))
        except:
            app.left_frame.log_message("一時作業フォルダの中身の削除に失敗しました")
            app.left_frame.log_message("処理を中断します")
            error_popup("一時作業フォルダの中身の削除に失敗しました")
            log_file_message("一時作業フォルダの中身の削除に失敗しました","error")
            #log_messageに出力した内容を全てlog_fileに出力
            time.sleep(0.1)
            textbox_to_log(app.left_frame.LoggingTextBox.get("1.0","end-1c"))
            app.left_frame.MainStartButton.configure(state="normal")
            return
    app.left_frame.log_message("一時作業フォルダの中身の削除が完了しました")
    
    #各データをtmpにコピー
    #外観検査のレシピ名をこの関数内で取る
    app.left_frame.log_message("各測定結果とトレイデータを作業フォルダにコピーします")
    error,path_dict,tray_data_list,surf_recipe,back_recipe=data_copy(app,address_dict,recipe_dict)
    if error==True:
        app.left_frame.log_message("一時作業フォルダへのコピーを実施しました")
        recipe_dict["SURF"]=surf_recipe
        recipe_dict["BACK"]=back_recipe
    else:
        app.left_frame.log_message("処理を中断します")
        error_popup(f"{error}")
        log_file_message("一時作業へのコピーに失敗しました","error")
        #log_messageに出力した内容を全てlog_fileに出力
        time.sleep(0.1)
        textbox_to_log(app.left_frame.LoggingTextBox.get("1.0","end-1c"))
        app.left_frame.MainStartButton.configure(state="normal")
        return

    #データマージを実施
    app.left_frame.log_message("データマージを実施します")
    error=datamerge.data_merge(app,address_dict,path_dict,recipe_dict) #address_dictにロット情報等が入る
    if error==True:
        app.left_frame.log_message("データマージが完了しました")
    else:
        app.left_frame.log_message("処理を中断します")
        #log_messageに出力した内容を全てlog_fileに出力
        time.sleep(0.1)
        textbox_to_log(app.left_frame.LoggingTextBox.get("1.0","end-1c"))
        error_popup(f"{error}")
        log_file_message("データマージ処理に失敗しました","error")
        #マージファイル以外のアップロードは実施する ver1.1.0
        error=data_upload(app,address_dict,tray_data_list)
        if error:
            app.left_frame.log_message("データをアップロードしました")
        else:
            app.left_frame.log_message("処理を中断します")
            log_file_message("データアップロード処理に失敗しました","error")
        app.left_frame.MainStartButton.configure(state="normal")
        return

    #データアップロード
    app.left_frame.log_message("データをアップロードします")
    error=data_upload(app,address_dict,tray_data_list)
    if error:
        app.left_frame.log_message("データをアップロードしました")
    else:
        app.left_frame.log_message("処理を中断します")
        error_popup("データアップロード処理に失敗しました")
        log_file_message("データアップロード処理に失敗しました","error")
        #log_messageに出力した内容を全てlog_fileに出力
        time.sleep(0.1)
        textbox_to_log(app.left_frame.LoggingTextBox.get("1.0","end-1c"))
        app.left_frame.MainStartButton.configure(state="normal")
        return

    #正常終了
    app.left_frame.log_message("*****処理が正常に終了しました*****")
    app.left_frame.MainStartButton.configure(state="normal")
    log_file_message("処理が正常に完了しました")
    messagebox.showinfo("確認","処理が正常に完了しました")

    return


