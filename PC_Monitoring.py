import psutil
from tkinter import *
import customtkinter
import time
import matplotlib.pyplot as plt
from PIL.ImageOps import expand
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import json

last_net_io=psutil.net_io_counters()
last_time=time.time()
customtkinter.set_default_color_theme("blue")

current_cpu=0
current_ram=0
def update_graph_cpu():
    global current_cpu
    current_cpu = psutil.cpu_percent(interval=None)
    cpu = current_cpu

    label_cpu.configure(text=f"{cpu}%")
    progress_cpu.set(cpu / 100)

    x_plot.append(len(x_plot))
    y_plot.append(cpu)

    x = x_plot[-60:]
    y = y_plot[-60:]

    line.set_data(x,y)
    ax.set_xlim(max(0,len(x_plot)-60),len(x_plot))
    cpu_canvas.draw()
    window.after(1000,update_graph_cpu)

def update_graph_ram():
    global current_ram
    current_ram = psutil.virtual_memory().percent
    ram=current_ram

    label_ram.configure(text=f"{ram}%")
    progress_ram.set(ram/100)

    x_plot1.append(len(x_plot1))
    y_plot1.append(ram)

    x = x_plot1[-60:]
    y = y_plot1[-60:]

    line1.set_data(x,y)
    ax1.set_xlim(max(0,len(x_plot1)-60),len(x_plot1))
    ram_canvas.draw()
    window.after(1000,update_graph_ram)

upload_kb=0
download_kb=0
def network():
    global last_net_io,last_time,download_kb,upload_kb
    try:
        net_io=psutil.net_io_counters()
        current_time=time.time()
        time_diff=current_time-last_time
        if time_diff==0:
            time_diff=1
        upload_speed=(net_io.bytes_sent-last_net_io.bytes_sent)/time_diff
        download_speed=(net_io.bytes_recv-last_net_io.bytes_recv)/time_diff

        upload_kb=upload_speed/1024
        download_kb=download_speed/1024

        label.configure( text=f"{upload_kb:.1f}KB/s", text_color="black")
        label1.configure( text=f"{download_kb:.1f}KB/s", text_color="black")
        last_net_io=net_io
        last_time=current_time
    except Exception as e:
        print("network error:",e)
        label.configure(text="0.00KB/s")
        label1.configure(text="0.00KB/s")
        last_net_io=psutil.net_io_counters()
        last_time=time.time()

    window.after(1000,network)

def top_five_processes():
    la=customtkinter.CTkLabel(frame_for_processes,text="Top CPU Usage",)
    la.place(x=10, y=50)
    sa=customtkinter.CTkLabel(frame_for_processes, text="Top Ram Usage", )
    sa.place(x=200, y=50)
    cpu_list=Listbox(frame_for_processes,width=35,height=15,bg="#1E1E1E",fg="white")
    cpu_list.place(x=10,y=70)
    ram_list = Listbox(frame_for_processes, width=35, height=15,bg="#1E1E1E",fg="white")
    ram_list.place(x=200,y=70)

    cpu_list.delete(0,END)
    ram_list.delete(0,END)
    procs=[]
    for proc in psutil.process_iter(['pid','name','cpu_percent','memory_percent']):
        try:
            cpu=proc.cpu_percent(interval=None)
            mem=proc.info['memory_percent']
            procs.append({'name':proc.info['name'],
                          'cpu_percent':cpu,
                          'memory_percent':mem})
        except (psutil.NoSuchProcess,psutil.AccessDenied,psutil.ZombieProcess):
            pass
    top_cpu=sorted(procs,key=lambda p:p['cpu_percent'],reverse=True)
    top_ram = sorted(procs, key=lambda p: p['memory_percent'], reverse=True)
    for p in top_cpu:
        cpu_list.insert(END,f"{p['name'][:20]:<20}{p['cpu_percent']:.1f}%")
    for i in top_ram:
        ram_list.insert(END,f"{i['name'][:20]:<20}{i['memory_percent']:.2f}%")
    window.after(2000,top_five_processes)

def Mini():
    window.withdraw()

    mini=customtkinter.CTkToplevel()
    mini.geometry("330x150")
    mini.overrideredirect(True)
    mini.attributes("-topmost",True)
    mini.attributes("-alpha",0.85)

    def start_move(e):
        mini.x=e.x
        mini.y=e.y
    def do_move(e):
        x=mini.winfo_x()+(e.x-mini.x)
        y=mini.winfo_y()+(e.y-mini.y)
        mini.geometry(f"+{x}+{y}")
    mini.bind("<Button-1>",start_move)
    mini.bind("<B1-Motion>",do_move)

    label_mini=customtkinter.CTkLabel(mini,text="CPU:--% ",font=("Arial",13,"bold"),anchor="w")
    label_mini.grid(row=0,column=0,padx=15,pady=(15,5),sticky="w")
    label_mini1 = customtkinter.CTkLabel(mini, text="Ram:--% ",font=("Arial",13,"bold"),anchor="w")
    label_mini1.grid(row=1,column=0,padx=15,pady=5,sticky="w")
    label_mini2 = customtkinter.CTkLabel(mini, text="Disk:--% ",font=("Arial",13,"bold"),anchor="w")
    label_mini2.grid(row=2,column=0,padx=15,pady=5,sticky="w")
    label_mini3 = customtkinter.CTkLabel(mini, text="Upload--% ",font=("Arial",13,"bold"),anchor="w")
    label_mini3.grid(row=1,column=2,padx=15,pady=5,sticky="w")
    label_mini4 = customtkinter.CTkLabel(mini, text="Download--% ", font=("Arial", 13, "bold"), anchor="w")
    label_mini4.grid(row=0, column=2, padx=15, pady=0, sticky="w")
    label_mini5 = customtkinter.CTkLabel(mini, text="Network: ", font=("Arial", 13, "bold"), anchor="w")
    label_mini5.grid(row=0, column=1, padx=10, pady=5, sticky="w")

    def update():
        global upload_kb,download_kb
        cpu=current_cpu
        ram=psutil.virtual_memory().percent
        disk=psutil.disk_usage('c:').percent
        label_mini.configure(text=f"CPU: {cpu}% ")
        label_mini1.configure(text=f"Ram: {ram}% ")
        label_mini2.configure(text=f"Disk: {disk}% ")
        label_mini3.configure(text=f"Upload: {upload_kb:.1f} KB/s")
        label_mini4.configure(text=f"Download: {download_kb:.1f} KB/s")
        if mini.winfo_exists():
            mini.after(1000,update)

    def close(event):
        mini.destroy()
    mini.bind("<Button-3>",close)

    update()


window=customtkinter.CTk()
window.geometry("1500x950")
window.resizable(False,False)

fig,ax=plt.subplots(figsize=(6,3.5))
x_plot=[]
y_plot=[]
line,=ax.plot([],[],color='#2A9D8F')
ax.set_ylim(0,100)
ax.set_xlim(0,60)
ax.set_xlabel("Time(s)",labelpad=2,loc='right')
ax.set_title("CPU")
fig.patch.set_facecolor('#212121')
ax.set_facecolor('#2b2b2b')
ax.tick_params(colors='white')
ax.title.set_color('white')
ax.xaxis.label.set_color('white')

for spine in ax.spines.values():
    spine.set_color('white')

cpu_canvas=FigureCanvasTkAgg(fig,master=window)
cpu_canvas.get_tk_widget().place(x=5,y=90)

fig1,ax1=plt.subplots(figsize=(6,3.5))
x_plot1=[]
y_plot1=[]
line1,=ax1.plot([],[],color='#2A9D8F')
ax1.set_ylim(0,100)
ax1.set_xlim(0,60)
ax1.set_xlabel("Time(s)",labelpad=2,loc='right')
ax1.set_title("Ram")
fig1.patch.set_facecolor('#212121')
ax1.set_facecolor('#2b2b2b')
ax1.tick_params(colors='white')
ax1.title.set_color('white')
ax1.xaxis.label.set_color('white')

for spine1 in ax1.spines.values():
    spine1.set_color('white')

ram_canvas=FigureCanvasTkAgg(fig1,master=window)
ram_canvas.get_tk_widget().place(x=650,y=90)


frame_cpu=customtkinter.CTkFrame(window,width=220,height=50)
frame_cpu.place(x=5,y=35)
frame_ram=customtkinter.CTkFrame(window,width=220,height=50)
frame_ram.place(x=650, y=35)


frame_disk=customtkinter.CTkFrame(window,width=600,height=80,fg_color="#1E1E1E")
frame_disk.place(x=5, y=490)
progress_cpu=customtkinter.CTkProgressBar(frame_cpu,orientation="horizontal")
progress_cpu.place(x=5, y=30)
progress_ram=customtkinter.CTkProgressBar(frame_ram,orientation="horizontal")
progress_ram.place(x=5, y=30)
progress_disk=customtkinter.CTkProgressBar(frame_disk,orientation="horizontal",width=300,height=30,progress_color="#1AA6A0")
progress_disk.place(x=5, y=30)
label_cpu = customtkinter.CTkLabel(frame_cpu,text="0.00")
label_ram = customtkinter.CTkLabel(frame_ram,text="0.00")
label_disk = customtkinter.CTkLabel(frame_disk,text="0.00")
label3 = customtkinter.CTkLabel(frame_cpu,text="Cpu:")
label4 = customtkinter.CTkLabel(frame_ram,text="Ram:")
label5 = customtkinter.CTkLabel(frame_disk,text="Disk:")
label_cpu.place(x=35, y=2)
label_ram.place(x=35, y=2)
label_disk.place(x=35, y=2)
label3.place(x=5, y=2)
label4.place(x=5, y=2)
label5.place(x=5, y=2)

disk = psutil.disk_usage('c:').percent
label_disk.configure(text=f"{disk}%")
progress_disk.set(disk/100)
window.after(1000)

frame_for_processes=customtkinter.CTkFrame(window,width=600,height=350)
frame_for_processes.place(x=0,y=590)

frame_all = customtkinter.CTkFrame(window, width=600, height=350)
frame_all.place(x=650, y=590)
circle_upload = customtkinter.CTkFrame(frame_all, width=250, height=250, corner_radius=120, border_width=5,
                                       border_color="blue")
circle_upload.place(x=40, y=70)
circle_download = customtkinter.CTkFrame(frame_all, width=250, height=250, corner_radius=120, border_width=5,
                                         border_color="blue")
circle_download.place(x=310, y=70)
meter = customtkinter.CTkFrame(circle_upload, width=60, height=30, fg_color="white")
meter.place(x=90, y=150)
meter1 = customtkinter.CTkFrame(circle_download, width=60, height=30, fg_color="white")
meter1.place(x=90, y=150)

label = customtkinter.CTkLabel(meter)
label.place(x=5, y=0)
label1 = customtkinter.CTkLabel(meter1)
label1.place(x=5, y=0)

label_for_network1=customtkinter.CTkLabel(circle_upload,text="upload speed",font=("Ariel",16))
label_for_network2=customtkinter.CTkLabel(circle_download,text="download speed",font=("Ariel",16))
label_for_network1.place(x=65, y=60)
label_for_network2.place(x=65, y=60)
label_for_network = customtkinter.CTkLabel(frame_all, text="Network speed",font=("Ariel",20))
label_for_network.place(x=225, y=30)
separator=customtkinter.CTkFrame(window,width=2,height=250,fg_color="gray")
separator.pack(side="right",fill="y",padx=170)
button=customtkinter.CTkLabel(window,text="Monitoring",fg_color="#0E8AAA",corner_radius=10,anchor="center",width=150)
button.place(x=5,y=0)
button1=customtkinter.CTkButton(window,text="Network",command=network)
button1.place(x=650,y=590)
button2=customtkinter.CTkButton(window,text="CPU and Ram usage",command=top_five_processes)
button2.place(x=5,y=590)
label_storage=customtkinter.CTkLabel(window,text="Storage",fg_color="#0E8AAA",corner_radius=10,anchor="center",width=150)
label_storage.place(x=0,y=450)
Mini_button=customtkinter.CTkButton(window,text="Mini mode",command=Mini)
Mini_button.place(x=1350,y=300)


def choose(value):
    if value=="dark":
        customtkinter.set_appearance_mode("dark")
    elif value=="light":
        customtkinter.set_appearance_mode("light")
    with open("theme.json","w")as f:
        json.dump({"theme":value},f)
def choose_colour(colour):
    if colour=="blue":
        btn_color="blue"
    elif colour=="green":
        btn_color="green"
    elif colour=="white":
        btn_color="white"
    elif colour=="grey":
        btn_color="grey"
    button.configure(fg_color=btn_color)
    button1.configure(fg_color=btn_color)
    button2.configure(fg_color=btn_color)

themes=["dark","light"]
colours=["blue","green","white","grey"]
combo=customtkinter.CTkComboBox(window,values=themes,command=choose)
value=combo.get()


def load_theme():
    try:
        with open("theme.json","r")as f:
            return json.load(f)["theme"]
    except:
        return "dark"

current_theme=load_theme()
customtkinter.set_appearance_mode(current_theme)

combo_for_colours=customtkinter.CTkComboBox(window,values=colours,command=choose_colour)
colour=combo_for_colours.get()
combo.place(x=1350,y=140)
combo_for_colours.place(x=1350,y=180)

update_graph_cpu()
update_graph_ram()

window.mainloop()
