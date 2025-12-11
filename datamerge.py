import settings
import datetime
from tkinter import messagebox

#配列に被りが無ければTrue
def has_duplicates(seq):
    return len(seq) == len(set(seq))

#配列の数字が順番通りであればTrue,入れ子になっていればFalse
def has_in_order(seq):
    return sorted(seq)==seq

#配列の数字に飛びが無ければOK
def has_skip(seq):
    return len(seq)==(seq[-1]-seq[0])+1

#エラー時のポップアップ表示
def error_popup(message):
    messagebox.showinfo("エラー",message)
    return

#トレイデータ読み込み
#仕掛け数・良品数を取得
def read_tray_data(path):
    data_dict={}
    serial_list=[] #シリアル番号バグ検出用
    flow_num=0
    end_num=0 #分割の切り替わり時に直前の最後のシリアルを覚えておく
    pass_num=0
    lot_num=0
    flow_num_list=[]

    try:
        tray_file=open(path,"r")
    except:
        error_popup(f"ARRAYデータが開けませんでした\n{path}")
        return False,serial_list,tray_header,data_dict,flow_num,lot_num,pass_num,flow_num_list

    tray_line=tray_file.readline()
    n=0
    while tray_line:
        if n==0:
            tray_header=[tray_line.replace("\n","").split(",")]
            #TOTAL列書き換えのためにindex取得
            total_index=tray_header[0].index("TOTAL")
        else:
            data=tray_line.replace("\n","").split(",")
            #TOTAL列がFFの場合は255に置き換える→一旦無
            lot_num+=1
            if "FF" in data[total_index]:
                pass_num+=1
                #data[total_index]="255"
            serial=int(data[0])
            if serial==1: #シリアルが1の時がロット分割タイミングと判断(トレイデータはこれでいい)
                flow_num+=1
                if flow_num>1:
                    end_num=serial_list[-1]
                    flow_num_list.append(end_num) #flow_num_listに分割前の最終シリアルを追加
                else:
                    flow_num_list.append(1)
            serial_list.append(end_num+serial)
            data_dict[end_num+serial]=data[1:]

        tray_line=tray_file.readline()
        n+=1
    tray_file.close()

    #serialのチェック
    #小型機用に連番チェックは外す
    if has_duplicates(serial_list) and has_skip(serial_list):
        return True,serial_list,tray_header,data_dict,flow_num,lot_num,pass_num,flow_num_list
    else:
        return False,serial_list,tray_header,data_dict,flow_num,lot_num,pass_num,flow_num_list
    
#summaryデータ読み込み
def read_summary_data(path):
    try:
        summary_file=open(path,"r")
    except:
        return False,0
    #wp工注部分のindex取得
    summary_line = summary_file.readline()#1行目
    wp_index=summary_line.split(",").index("WpOrderNo")
    summary_line = summary_file.readline()#2行目
    wplotno=summary_line.split(",")[wp_index]

    summary_file.close()

    return True,wplotno

#DCデータ読み込み
def read_dc_data(path,flow_num_list,app):
    dc_file=open(path,"r")
    dc_line=dc_file.readline()
    flag=False
    data_dict={}
    dc_header=[]
    serial_list=[] #シリアル番号バグ検出用
    flow_num=0
    end_num=0 #分割の切り替わり時のために直前の最後のシリアルを覚えておく
    time_list=[] #最終チップ測定時間

    #ver1.7.1で追加(新旧DCデータに対応)
    dc_test_item_start_col=0
    while dc_line:
        if flag:
            data=dc_line.replace("\n","").split(",")[:-1]
            try:
                #if data[5]!="/$": #"/$"はヘッダーが途中で挟まっているパターン
                if data[4]=="1" or data[4]=="4": #データ出力行の場合、_ID1.TXTの場合は5列目は1,_ID2.TXTの場合は5列目は4になっている
                    serial=int(data[5])
                    time_list.append(data[1]) #測定時間をリストに追加
                    if len(serial_list)==0 or end_num+serial<=serial_list[-1]: #1つめのシリアル or serialが1個前より小さい時にflow_numをupする
                        print(f"end_num:{end_num}")
                        print(f"end_num+serial:{end_num+serial}")
                        flow_num+=1
                        if flow_num>len(flow_num_list): #分割回数がトレイデータの分割より多い
                            print("DC分割異常")
                            return False,dc_header,data_dict,flow_num,time_list

                        if flow_num>1:
                            end_num=flow_num_list[flow_num-1] #traydataの分割時の最終シリアルと合わせる
                    serial_list.append(end_num+serial)
                    data_dict[end_num+serial]=data[13:]
            except: #serialが整数もしくは分割時のヘッダーではない場合
                return False,dc_header,data_dict,flow_num,time_list

        #dcのheaderは全部で5行
        #Ver1.7.0でdata[10]->daga[13]に変更 
        #Ver1.7.1で旧DCデータが来た際のチェックを追加

        if flag==False and "AllTotal" in dc_line:
            if "Tstage" in dc_line: #新フォーマット
                dc_test_item_start_col=13
            else: #旧フォーマット
                dc_test_item_start_col=10
            data=dc_line.replace("\n","").split(",")[:-1] #最終要素が空文字列になっているので削除
            dc_header.append(data[dc_test_item_start_col:]) #header:CONT_CHK以降を取り出し
        if flag==False and "Condition" in dc_line:
            data=dc_line.replace("\n","").split(",")[:-1]
            dc_header.append(data[dc_test_item_start_col:]) #規格上限:CONT_CHK以降を取り出し
        if flag==False and "MesuRange" in dc_line:
            data=dc_line.replace("\n","").split(",")[:-1]
            dc_header.append(data[dc_test_item_start_col:]) #規格上限:CONT_CHK以降を取り出し
        if flag==False and "MesuLimitHi" in dc_line:
            data=dc_line.replace("\n","").split(",")[:-1]
            dc_header.append(data[dc_test_item_start_col:]) #規格上限:CONT_CHK以降を取り出し
        if flag==False and "MesuLimitLow" in dc_line:
            data=dc_line.replace("\n","").split(",")[:-1]
            dc_header.append(data[dc_test_item_start_col:]) #規格下限：CONT_CHK以降を取り出し
            flag=True

        dc_line=dc_file.readline()

    dc_file.close()

    #FlowNumのチェック
    if flow_num != len(flow_num_list):
        app.left_frame.log_message("処理の分割回数がトレイデータとDC結果で異なります.")
        return False,dc_header,data_dict,flow_num,time_list

    #serialのチェック
    if has_duplicates(serial_list) and has_in_order(serial_list):
        return True,dc_header,data_dict,flow_num,time_list
    else:
        print(serial_list)
        return False,dc_header,data_dict,flow_num,time_list

#ACデータ読み込み
def read_ac_data(path,flow_num_list,app):
    ac_file=open(path,"r")
    ac_line=ac_file.readline()
    header_flag=False
    data_flag=False
    data_dict={}
    ac_header=[]
    serial_list=[] #シリアル番号バグ検出用
    flow_num=0
    end_num=0 #分割の切り替わり時に直前の最後のシリアルを覚えておく
    slice_flag=True #最終列を切る必要があるかどうか
    while ac_line:
        if data_flag:
            data=ac_line.replace("\n","").split(",")
            #AC測定の最終列に空列があれば最終列切る
            if slice_flag:
                data=data[:-1]

            try:
                serial=int(data[0])
                if len(serial_list)==0 or end_num+serial<=serial_list[-1]: #len(serial_list)が0 or serialが1個前より小さい時にflow_numをupする
                    flow_num+=1
                    if flow_num>len(flow_num_list): #分割回数がトレイデータの分割より多い
                        print("分割異常")
                        return False,ac_header,data_dict,flow_num
                    if flow_num>1:
                        #end_num=serial_list[-1]
                        end_num=flow_num_list[flow_num-1] #traydataの分割時の最終シリアルと合わせる
                serial_list.append(end_num+serial)
            except: #serialが整数ではない場合
                print(f"整数ではない:{data[0]}")
                return False,ac_header,data_dict,flow_num
            data_dict[end_num+serial]=data[1:]

        #header取得
        if header_flag:
            #AC測定の最終列に空列があれば最終列切る
            if slice_flag:
                data=ac_line.replace("\n","").split(",")[:-1]
            else:
                data=ac_line.replace("\n","").split(",")

            ac_header.append(data[1:])

        if header_flag and "Unit" in ac_line:
            data_flag=True
            header_flag=False

        #acheaderは60行ぐらいある
        if "GO/NG" in ac_line:
            header_flag=True
            data=ac_line.replace("\n","").split(",")
            #AC測定の最終列に空列があるかを判定して、あれば今後全てのdataの最終列を切る
            if data[-1]=="":
                slice_flag=True
            else:
                slice_flag=False

            if slice_flag:
                data=data[:-1]

            ac_header.append(data[1:])

        ac_line=ac_file.readline()

    ac_file.close()

    #FlowNumのチェック
    if flow_num != len(flow_num_list):
        app.left_frame.log_message("処理の分割回数がトレイデータとDC結果で異なります.")

    #serialのチェック
    if has_duplicates(serial_list) and has_in_order(serial_list):
        return True,ac_header,data_dict,flow_num
    else:
        return False,ac_header,data_dict,flow_num
    
#外観データ読み込み
def read_insp_data(path,flow_num_list):
    if settings.INSP_TYPE=="FILE":
        insp_file=open(path,"r")
        insp_line=insp_file.readline()
        flag=False
        data_dict={}
        serial_list=[] #シリアル番号バグ検出用
        flow_num=0
        end_num=0 #分割の切り替わり時に直前の最後のシリアルを覚えておく
        while insp_line:
            if flag:
                data=insp_line.replace("\n","").split(",")
                try:
                    serial=int(data[collet_index])
                    if len(serial_list)!=0:
                        if end_num+serial<serial_list[-1]: #serialが1個前より小さい時にflow_numをupする
                            flow_num+=1
                            if flow_num>len(flow_num_list): #分割回数がトレイデータの分割より多い
                                return False,data_dict,flow_num
                            if flow_num>1:
                                #end_num=serial_list[-1]
                                end_num=flow_num_list[flow_num-1] #traydataの分割時の最終シリアルと合わせる
                    else:
                        flow_num+=1

                    serial=end_num+serial

                    if serial in serial_list: #すでにシリアルがある場合
                        delete_index=serial_list.index(serial) #すでにあるシリアルのインデックスを取得して削除
                        del serial_list[delete_index]
                        del data_dict[serial]
                    serial_list.append(serial)
                except: #serialが整数ではない場合
                    return False,data_dict,flow_num

                data_dict[serial]=[data[ngcode_index]]

            if "NgCode" in insp_line and "Collet" in insp_line:
                data=insp_line.replace("\n","").split(",")
                collet_index=data.index("Collet Number")
                ngcode_index=data.index("NgCode")
                flag=True

            insp_line=insp_file.readline()
        insp_file.close()

        return True,data_dict,flow_num
    elif settings.INSP_TYPE=="FOLDER":
        flow_num=len(path)
        data_dict={}
        serial_list=[] #シリアル番号バグ検出用
        end_num=0 #分割の切り替わり時に直前の最後のシリアルを覚えておく
        for file_num,result_path in enumerate(path):
            insp_file=open(result_path,"r")
            insp_line=insp_file.readline()
            flag=False
            if file_num==0:
                end_num=0
            else:
                try:
                    end_num=flow_num_list[file_num]
                except:
                    return False,data_dict,flow_num

            while insp_line:
                if flag:
                    data=insp_line.replace("\n","").split(",")
                    try:
                        serial=end_num+int(data[collet_index])
                        if serial in serial_list: #すでにシリアルがある場合
                            delete_index=serial_list.index(serial) #すでにあるシリアルのインデックスを取得して削除
                            del serial_list[delete_index]
                            del data_dict[serial]
                        serial_list.append(serial)
                    except: #serialが整数ではない場合
                        return False,data_dict,flow_num

                    data_dict[serial]=[data[ngcode_index]]

                if "NgCode" in insp_line and "Collet" in insp_line:
                    data=insp_line.replace("\n","").split(",")
                    collet_index=data.index("Collet Number")
                    ngcode_index=data.index("NgCode")
                    flag=True

                insp_line=insp_file.readline()
            insp_file.close()

        return True,data_dict,flow_num
    else:
        return False,data_dict,flow_num

#データマージを実施
def data_merge(app,address_dict,path_dict,recipe_dict):

    header_dict={} #各測定のヘッダーを入れる
    data_dict={} #各測定のdataを入れる
    flow_num_dict={} #各測定の流動回数を入れる(シリアルが1になったタイミングをカウント)
    test_start_time="" #処理開始時間(DC1の1チップ目)
    test_end_time="" #処理終了時間(DC2の最終チップ)

    app.left_frame.log_message("トレイデータの読み込みを開始")
    error,serial_list,tray_header,tray_data,flow_num,lot_num,pass_num,flow_num_list=read_tray_data(path_dict["TRAY"])
    header_dict["TRAY"]=tray_header
    data_dict["TRAY"]=tray_data
    flow_num_dict["TRAY"]=flow_num
    if error==False:
        app.left_frame.log_message("トレイデータでシリアル番号異常が発見されました")
        return "トレイデータでシリアル番号異常が発見されました"
    app.left_frame.log_message(f"トレイデータの読み込みが完了 仕掛かり数{lot_num} 良品数{pass_num}")

    #summaryを読み込んでwp工注を取得(address_dict["WPLOT"]にwp工注名を入れる)
    app.left_frame.log_message("トレイデータの読み込みを開始")
    if "SUMMARY" not in path_dict:
        if messagebox.askokcancel("確認","summaryファイルが見つかりません。\nマージを継続しますか？"):
            address_dict["WPLOT"]=""
        else:
            app.left_frame.log_message("_summaryファイルが見つかりませんでした")
            return "summaryファイルが見つかりませんでした"
    else:
        error,wplotno=read_summary_data(path_dict["SUMMARY"])
        address_dict["WPLOT"]=wplotno
        if error==False:
            app.left_frame.log_message("summaryファイルが開けませんでした")
            return "summaryファイルが開けませんでした"
        app.left_frame.log_message(f"summaryファイルの読み込みが完了 WPロット名{wplotno}")

    if "DC1" in path_dict:
        app.left_frame.log_message("DC1データの読み込みを開始")
        error,dc1_header,dc1_data,flow_num,time_list=read_dc_data(path_dict["DC1"],flow_num_list,app)
        header_dict["DC1"]=dc1_header
        data_dict["DC1"]=dc1_data
        flow_num_dict["DC1"]=flow_num
        test_start_time=time_list[0]
        if error==False:
            app.left_frame.log_message("DC1データでシリアル番号異常が発見されました")
            return "DC1データでシリアル番号異常が発見されました"
        app.left_frame.log_message("DC1データの読み込みが完了")

    if "AC1" in path_dict:
        app.left_frame.log_message("AC1データの読み込みを開始")
        error,ac1_header,ac1_data,flow_num=read_ac_data(path_dict["AC1"],flow_num_list,app)
        header_dict["AC1"]=ac1_header
        data_dict["AC1"]=ac1_data
        flow_num_dict["AC1"]=flow_num
        if error==False:
            app.left_frame.log_message("AC1データでシリアル番号異常が発見されました")
            return "AC1データでシリアル番号異常が発見されました"
        app.left_frame.log_message("AC1データの読み込みが完了")

    if "AC2" in path_dict:
        app.left_frame.log_message("AC2データの読み込みを開始")
        error,ac2_header,ac2_data,flow_num=read_ac_data(path_dict["AC2"],flow_num_list,app)
        header_dict["AC2"]=ac2_header
        data_dict["AC2"]=ac2_data
        flow_num_dict["AC2"]=flow_num
        if error==False:
            app.left_frame.log_message("AC2データでシリアル番号異常が発見されました")
            return "AC2データでシリアル番号異常が発見されました"
        app.left_frame.log_message("AC2データの読み込みが完了")

    if "DC2" in path_dict:
        app.left_frame.log_message("DC2データの読み込みを開始")
        error,dc2_header,dc2_data,flow_num,time_list=read_dc_data(path_dict["DC2"],flow_num_list,app)
        header_dict["DC2"]=dc2_header
        data_dict["DC2"]=dc2_data
        flow_num_dict["DC2"]=flow_num
        test_end_time=time_list[-1]
        if error==False:
            app.left_frame.log_message("DC2データでシリアル番号異常が発見されました")
            return "DC2データでシリアル番号異常が発見されました"
        app.left_frame.log_message("DC2データの読み込みが完了")

    if "SURF" in path_dict:
        app.left_frame.log_message("表面外観データの読み込みを開始")
        error,surf_data,flow_num=read_insp_data(path_dict["SURF"],flow_num_list)
        header_dict["SURF"]=[["Surface"]]
        data_dict["SURF"]=surf_data
        flow_num_dict["SURF"]=flow_num
        if error==False:
            app.left_frame.log_message("表面外観データでシリアル番号異常が発見されました")
            return "表面外観データでシリアル番号異常が発見されました"
        app.left_frame.log_message("表面外観データの読み込みが完了")

    if "BACK" in path_dict:
        app.left_frame.log_message("裏面外観データの読み込みを開始")
        error,back_data,flow_num=read_insp_data(path_dict["BACK"],flow_num_list)
        header_dict["BACK"]=[["Back"]]
        data_dict["BACK"]=back_data
        flow_num_dict["BACK"]=flow_num
        if error==False:
            app.left_frame.log_message("裏面外観データでシリアル番号異常が発見されました")
            return "裏面外観データでシリアル番号異常が発見されました"
        app.left_frame.log_message("裏面外観データの読み込みが完了")

    #1個前の測定にないserialが混ざってないかを確認
    app.left_frame.log_message("各測定で前工程Failチップを測定していないかを確認")
    for i,key in enumerate(data_dict):
        if i==0: #トレイになる
            key_before=key
        else:
            serial_list_before=list(data_dict[key_before].keys())
            serial_list_after=list(data_dict[key].keys())
            if not all(element in serial_list_before for element in serial_list_after):
                for element in serial_list_after:
                    if element not in serial_list_before:
                        break
                app.left_frame.log_message(f"{key}に異常なシリアルが含まれます->serial:{element}")
                return f"{key}に異常なシリアルが含まれます"
            key_before=key

    app.left_frame.log_message("各測定で前工程Failチップを測定していないかが完了")

    #取得したデータを用いてマージファイルを作成
    output_file_path=address_dict["TMP"]+"/"+address_dict["LOT"]+"_ALL.csv"
    output_file=open(output_file_path,"w")
    #header作成
    start_column_dict={}
    for i in range(61):
        output_line=""
        if i>0:
            output_data=["" for j in range(max_column)]

        if i==0: #1行目
            output_data=["Header","BIN","項目名","測定情報","WPlotno","ATPlotno",]
            for key in header_dict:
                if key!="SURF" and key!="BACK":
                    output_data.append(key+"→")
                    #header行をユニークにするために内容を書き換える
                    if key=="TRAY": #℃の部分を書き換える
                        for i,item in enumerate(header_dict[key][0]):
                            if item=="℃":
                                header_dict[key][0][i]=header_dict[key][0][i-1]+"_"+"℃"
                    #else: #KEY_itemの形に書き換える(レシピの方でカバーしてもらうため一旦機能を使用しない)
                    #    tmp_list = [key+"_"+s for s in header_dict[key][0]]
                    #    header_dict[key][0] = tmp_list
                elif key=="SURF":
                    output_data.append("GK→")
                elif key=="BACK" and "GK→" not in output_data:
                    output_data.append("GK→")
                start_column_dict[key]=len(output_data) #各測定の開始列を保存
                output_data+=header_dict[key][0]
            max_column=len(output_data)
            output_line+=",".join(output_data)+"\n"
            output_file.write(output_line)
            continue
        elif i==1: #2行目は装置名とレシピ名を入れる
            output_data[2]="マージバーション"
            output_data[3]=settings.VERSION
        elif i==2 or i==3: #3,4行目はDCと3行目：測定日,4行目：AC1レシピ
            for key in header_dict:
                if key=="DC1":
                    start_column=start_column_dict["DC1"]
                    if i==2:
                        output_data[start_column-1]="Condition"
                    elif i==3:
                        output_data[start_column-1]="MesuRange"
                    output_data[start_column:start_column+len(header_dict[key][i-2])]=header_dict[key][i-1]
                elif key=="DC2":
                    start_column=start_column_dict["DC2"]
                    if i==2:
                        output_data[start_column-1]="Condition"
                    elif i==3:
                        output_data[start_column-1]="MesuRange"
                    output_data[start_column:start_column+len(header_dict[key][i-2])]=header_dict[key][i-1]

            #測定日とAC1レシピを追加
            if i==2:
                output_data[2]="装置"
                output_data[3]=address_dict["MACHINE_NAME"]
            elif i==3:
                output_data[2]="測定開始時刻"
                output_data[3]=test_start_time

        elif i>=4 and i<58: #5行目から58行目まではACだけ 5行目：AC1,6行目：AC2,7行目：DC2
            for key in header_dict:
                if key=="AC1":
                    start_column=start_column_dict["AC1"]
                    output_data[start_column:start_column+len(header_dict[key][i-3])]=header_dict[key][i-3]
                elif key=="AC2":
                    start_column=start_column_dict["AC2"]
                    output_data[start_column:start_column+len(header_dict[key][i-3])]=header_dict[key][i-3]
            if i==4:
                output_data[2]="測定終了時刻"
                output_data[3]=test_end_time
            if i==5:
                output_data[2]="DC1レシピ"
                if "DC1" in recipe_dict:
                    output_data[3]=recipe_dict["DC1"]
            if i==6:
                output_data[2]="AC1レシピ"
                if "AC1" in recipe_dict:
                    output_data[3]=recipe_dict["AC1"]
            elif i==7:
                output_data[2]="AC2レシピ"
                if "AC2" in recipe_dict:
                    output_data[3]=recipe_dict["AC2"]
            elif i==8:
                output_data[2]="DC2レシピ"
                if "DC2" in recipe_dict:
                    output_data[3]=recipe_dict["DC2"]
            elif i==9:
                output_data[2]="表面外観レシピ"
                if "DC2" in recipe_dict:
                    output_data[3]=recipe_dict["SURF"]
            elif i==10:
                output_data[2]="裏面外観レシピ"
                if "DC2" in recipe_dict:
                    output_data[3]=recipe_dict["BACK"]
            elif i==11:
                output_data[2]="仕掛かり数"
                if "DC2" in recipe_dict:
                    output_data[3]=str(lot_num)
            elif i==12:
                output_data[2]="良品数"
                if "DC2" in recipe_dict:
                    output_data[3]=str(pass_num)

        elif i==58 or i==59: #59,60行目はDC・AC
            for key in header_dict:
                if key=="DC1":
                    start_column=start_column_dict["DC1"]
                    if i==58:
                        output_data[start_column-1]="MesuLimitHigh"
                    elif i==59:
                        output_data[start_column-1]="MesuLimitLow"
                    output_data[start_column:start_column+len(header_dict[key][i-55])]=header_dict[key][i-55]
                elif key=="AC1":
                    start_column=start_column_dict["AC1"]
                    output_data[start_column:start_column+len(header_dict[key][i-3])]=header_dict[key][i-3]
                elif key=="AC2":
                    start_column=start_column_dict["AC2"]
                    output_data[start_column:start_column+len(header_dict[key][i-3])]=header_dict[key][i-3]
                elif key=="DC2":
                    start_column=start_column_dict["DC2"]
                    if i==58:
                        output_data[start_column-1]="MesuLimitHigh"
                    elif i==59:
                        output_data[start_column-1]="MesuLimitLow"
                    output_data[start_column:start_column+len(header_dict[key][i-55])]=header_dict[key][i-55]
        elif i==60: #61行目はACのみ
            for key in header_dict:
                if key=="AC1":
                    start_column=start_column_dict["AC1"]
                    output_data[start_column:start_column+len(header_dict[key][i-3])]=header_dict[key][i-3]
                elif key=="AC2":
                    start_column=start_column_dict["AC2"]
                    output_data[start_column:start_column+len(header_dict[key][i-3])]=header_dict[key][i-3]
                elif key=="SURF":
                    start_column=start_column_dict["SURF"]
                    output_data[start_column]="ng_code"
                elif key=="BACK":
                    start_column=start_column_dict["BACK"]
                    output_data[start_column]="ng_code"

        output_line+=",".join(output_data)+"\n"
        output_file.write(output_line)

    #data
    for s in serial_list:
        output_data=["" for j in range(max_column) ]
        output_line=""
        #5列目にwp工注、6列目にat工注を入れる
        output_data[4]=address_dict["WPLOT"]
        output_data[5]=address_dict["LOT"]
        for key in data_dict:
            data=data_dict[key]
            start_column=start_column_dict[key]
            if key=="TRAY":
               output_data[start_column]=str(s)
               output_data[start_column+1:start_column+1+len(data[s])]=data[s]
            else: 
                if s in data:
                    output_data[start_column:start_column+len(data[s])]=data[s]

        output_line+=",".join(output_data)+"\n"
        output_file.write(output_line)

    output_file.close()

    return True
