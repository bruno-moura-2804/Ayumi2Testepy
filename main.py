import tkinter as tk
from ayumi import Ayumi
from interface import AyumiInterface

def main():
    root = tk.Tk()
    root.withdraw()
    
    ayumi = Ayumi()
    interface = AyumiInterface(root, ayumi)
    
    # Saudação inicial
    interface.saudacao_inicial()
    
    root.mainloop()

if __name__ == "__main__":
    main()