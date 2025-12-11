import tkinter as tk
from tkinter import filedialog, scrolledtext, ttk

class FileApp:
    def __init__(self, root):
        self.root = root
        self.root.title("結果比較")
        self.root.geometry("600x550+10+10")

        # 上のフレーム
        self.top_frame = tk.Frame(root,width=500)
        self.top_frame.grid(row=0, column=0, columnspan=2,sticky="nsew")

        # 下のフレーム1
        self.bottom_left_frame = tk.Frame(root,width=250)
        self.bottom_left_frame.grid(row=1,column=0,sticky="nsew")

        # 下のフレーム2
        self.bottom_right_frame = tk.Frame(root,width=250)
        self.bottom_right_frame.grid(row=1,column=1,sticky="nsew")

        # エントリーとファイル選択ボタンのセットを2つ作成
        self.label=tk.Label(self.top_frame,text="旧ソフトの結果")
        self.label.grid(row=0, column=0, padx=5, pady=5)
        self.entry1 = tk.Entry(self.top_frame, width=50)
        self.entry1.grid(row=0, column=1, padx=5, pady=5)
        self.button1 = tk.Button(self.top_frame, text="ファイル選択", command=lambda: self.select_file(self.entry1))
        self.button1.grid(row=0, column=2, padx=5, pady=5)

        self.label=tk.Label(self.top_frame,text="新ソフトの結果")
        self.label.grid(row=1, column=0, padx=5, pady=5)
        self.entry2 = tk.Entry(self.top_frame, width=50)
        self.entry2.grid(row=1, column=1, padx=5, pady=5)
        self.button2 = tk.Button(self.top_frame, text="ファイル選択", command=lambda: self.select_file(self.entry2))
        self.button2.grid(row=1, column=2, padx=5, pady=5)

        # スタートボタン
        self.start_button = tk.Button(self.top_frame, text="ヘッダー取得", command=self.get_header,fg="blue")
        self.start_button.grid(row=0, column=3, rowspan=2, padx=5)

        #tree
        self.tree=ttk.Treeview(self.bottom_left_frame,columns=("ID","Header"),show="headings",height=22)
        self.tree.bind("<<TreeviewSelect>>",self.on_tree_select)
        # 列の見出し設定
        self.tree.heading("ID",text="ID")
        self.tree.heading("Header",text="Header")

        self.tree.column("ID",width=50)
        self.tree.column("Header", width=150)

        scrollbar=ttk.Scrollbar(self.bottom_left_frame,orient=tk.VERTICAL,command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        self.tree.grid(row=0,column=0,padx=(10,0),pady=10,sticky="nsew")
        scrollbar.grid(row=0,column=1,pady=10,sticky="ns")

        # 処理結果を示すテキストボックス
        self.result_text = scrolledtext.ScrolledText(self.bottom_right_frame, wrap=tk.WORD,width=48,height=35)
        self.result_text.grid(row=0, column=0,padx=5,pady=10,sticky="NSEW")

    def select_file(self, entry):
        file_path = filedialog.askopenfilename()
        if file_path:
            entry.delete(0, tk.END)
            entry.insert(0, file_path)

    def get_header(self):
        #treeを全て削除
        for item in self.tree.get_children():
            self.tree.delete(item)

        old_result_file_path = self.entry1.get()
        new_result_file_path = self.entry2.get()

        prefix_list=["TEST1","TEST2","TEST3","TEST4","TEST5","TEST6","DC1","AC1","AC2","DC2"]
        #旧ソフトのファイルのヘッダー読込
        old_result_file=open(old_result_file_path,"r")
        line=old_result_file.readline()
        n=0 #行数
        self.old_header_dict={}
        self.old_data_dict={}
        while line:

            if n==0:
                header=line.replace("\n","").split(",")
                prefix="" 
                for i,h in enumerate(header):
                    flag=False
                    if h=="GK→":
                        prefix=""
                    elif h=="SP3":
                        prefix=""
                    else:
                        for x in prefix_list:
                            if x in h:
                                prefix=x+"_"
                                flag=True
                    if flag:
                        header_name=h
                        self.old_header_dict[header_name]=i
                        self.old_data_dict[header_name]=[]
                    else:
                        header_name=prefix+h
                        self.old_header_dict[header_name]=i
                        self.old_data_dict[header_name]=[]
            
            if n>0:
                data=line.replace("\n","").split(",")

                for key in self.old_header_dict:
                    column=self.old_header_dict[key]
                    self.old_data_dict[key].append(data[column])

            line=old_result_file.readline()
            n+=1
        old_result_file.close()

        #新ソフトのファイルのヘッダー読込
        new_result_file=open(new_result_file_path,"r")
        line=new_result_file.readline()
        n=0 #行数
        self.new_header_dict={}
        self.new_data_dict={}
        while line:

            if n==0:
                header=line.replace("\n","").split(",")
                for i,h in enumerate(header):
                    header_name=h
                    self.new_header_dict[header_name]=i
                    self.new_data_dict[header_name]=[]
            
            if n>0:
                data=line.replace("\n","").split(",")

                for key in self.new_header_dict:
                    column=self.new_header_dict[key]
                    self.new_data_dict[key].append(data[column])

            line=new_result_file.readline()
            n+=1
        new_result_file.close()

        #header比較
        columns=[]
        for old_key in self.old_header_dict:
            for new_key in self.new_header_dict:
                if old_key==new_key:
                    columns.append(old_key)

        #columnsをtreeに出力
        for i,col in enumerate(columns):
            self.tree.insert("","end",iid=i,values=(i+1,col))

    def on_tree_select(self,event):
        selected_item = self.tree.selection()[0]  # 選択された行のIDを取得
        values = self.tree.item(selected_item, "values")  # 選択された行の値を取得
        self.check_diff(values[1])

    def check_diff(self,header):
        self.result_text.delete(0.,tk.END)
        old_data=self.old_data_dict[header]
        new_data=self.new_data_dict[header]
        output_base="[%-4s] old:%-8s new:%-8s\n"
        #行数出力
        output=output_base%("LNUM",str(len(old_data)),str(len(new_data)))
        self.result_text.insert(tk.END,output)

        for i in range(len(old_data)):
            if(old_data[i]!=new_data[i]):
                output=output_base%(str(i+2),old_data[i],new_data[i]) #+2はエクセルの行数に合わせるため
                self.result_text.insert(tk.END,output)

if __name__ == "__main__":
    root = tk.Tk()
    app = FileApp(root)
    root.mainloop()
