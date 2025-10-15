from stack import *
from parser import *
from aes_encrypt_bytes import aes_encrypt_bytes
from aes_decrypt_bytes import *
from math import ceil, sqrt
from PIL import Image
import tkinter as tk
from tkinter import messagebox
class VirtualMachine:
    text_start_address = 0
    text_size = 10000

    key_start_address = 10000
    key_size = 16

    ciphertext_start_address = 10016
    ciphertext_size = 10016
    memory_size = 32768 #bytes (32KB)

    def __init__(self):
        self.memory = [0] * self.memory_size
        self.registers = {"PC" : 0, 
                          "R_STATE" : 0} 
        self.stack = Stack()
   

    def lanzar_formulario_inicio():
        """
        Crea una ventana emergente para que el usuario ingrese la clave y el mensaje.
        Valida las longitudes y guarda los datos en 'key.txt' y 'message.txt'.
        """
        
        # --- Funciones de Validación y Guardado ---
        
        def validar_y_guardar():
            """Valida las longitudes y, si son correctas, guarda los archivos y cierra la ventana."""
            key_input = key_entry.get()
            message_input = message_input = message_entry.get("1.0", tk.END)
            
            # 1. Validación de la Clave
            if len(key_input) != 16 or ' ' in key_input:
                messagebox.showerror(
                    "Error de Clave", 
                    "La clave debe tener exactamente 16 caracteres de largo y no debe contener espacios."
                )
                return

            # 2. Validación del Mensaje
            if len(message_input) > 10000:
                messagebox.showerror(
                    "Error de Mensaje", 
                    f"El mensaje es demasiado largo. Máximo: 10000 caracteres. Actual: {len(message_input)}"
                )
                return

            # 3. Guardar archivos
            try:
                with open("/Users/paez1/Downloads/BAUM2/Machine/data/key.txt", "w") as f_key:
                    f_key.write(key_input)
                
                with open("/Users/paez1/Downloads/BAUM2/Machine/data/message.txt", "w") as f_msg:
                    f_msg.write(message_input)
                
                messagebox.showinfo("Éxito", "Archivos 'key.txt' y 'message.txt' guardados correctamente. El programa continuará.")
                root.destroy()  # Cierra la ventana y permite que el código principal continúe
                
            except Exception as e:
                messagebox.showerror("Error de Archivo", f"No se pudieron guardar los archivos: {e}")


        # --- Configuración de la Ventana (GUI) ---
        
        root = tk.Tk()
        root.title("Configuración de Cifrado")
        # Establecer la ventana en el centro
        root.eval('tk::PlaceWindow . center') 
        
        # 1. Campo de la Clave (Key)
        key_label = tk.Label(root, text="Clave (Key) - 16 caracteres exactos, sin espacios:")
        key_label.pack(pady=5)
        
        key_entry = tk.Entry(root, width=50) # Usamos '*' para ocultar la clave
        key_entry.pack(pady=5, padx=10)
        
        # 2. Campo del Mensaje
        message_label = tk.Label(root, text="Mensaje a Encriptar - Máximo 10000 caracteres:")
        message_label.pack(pady=5)
        
        # Usamos un widget Text para permitir múltiples líneas, pero limitamos el contenido
        message_entry = tk.Text(root, width=60, height=10)
        message_entry.pack(pady=5, padx=10)

        # 3. Botón de Guardar
        save_button = tk.Button(root, text="Encriptar y Continuar", command=validar_y_guardar)
        save_button.pack(pady=20)
        
        # Asegura que el foco esté en la ventana y se mantenga abierta
        root.mainloop()


    lanzar_formulario_inicio()

    print("El programa ha continuado después de guardar los archivos.") 
    # A partir de aquí, tu código de VirtualMachine puede ejecutarse y leer 'key.txt' y 'message.txt'.
    def execute(self, instructions):
        for instr, args in instructions:
            print(f"Executing: {instr} {args}")
            try: 
                if instr == "LOAD_TEXT":
                    self.load_text(args[0])
                elif instr == "LOAD_KEY":
                    self.load_key(args[0])
                elif instr == "AES_ENCRYPT":
                    self.aes_encrypt()
                elif instr == "TO_BITMAP":
                    self.to_bitmap()
                elif instr == "SAVE_IMAGE":
                    self.save_image(args[0])
                elif instr == "LOAD_IMAGE":
                    self.load_image(args[0])
                elif instr == "EXTRACT_FROM_BITMAP":
                    self.extract_from_bitmap()
                elif instr == "AES_DECRYPT":
                    self.aes_decrypt()
                elif instr == "SHOW_PLAINTEXT":
                    self.show_plaintext()
                else:
                    print(f"Unknown instruction: {instr}")

                self.print_state()
            
            except Exception as e:
                print(f"Error executing {instr}: {e}")
                self.registers["R_STATE"] = 1
                self.print_state()
                break
            
    def print_state(self):
        print("Registers:")
        for reg, val in self.registers.items():
            print(f" {reg}: {val}")
        print("Stack (top -> bottom):")
        for i, val in enumerate(reversed(self.stack.items())):
            print(f" {i}: {val}")
        print("-" * 30)
    
    def load_text(self, path):
        try:
            with open(path, "r") as file: 
                text = (file.read())
                byte_data = text.encode('utf-8') 

                if len(byte_data) > VirtualMachine.text_size:
                    raise ValueError("Input text too large for memory")

                for index, byte in enumerate(byte_data):
                    self.memory[VirtualMachine.text_start_address + index] = byte
                
                self.stack.push(VirtualMachine.text_start_address)
                self.stack.push(len(byte_data))
                self.registers["PC"] = self.registers["PC"] +1
                self.registers["R_STATE"] = 0 

        except:
            print("Error loading the file")
            self.registers["R_STATE"] = 1 

    def load_key(self, path):
        try:
            with open(path, 'r') as file:
                key = file.read()
                key_bytes = key.encode('utf-8')
                if len(key_bytes) > VirtualMachine.key_size:
                    raise ValueError("Key too large")

                if len(key_bytes) > VirtualMachine.key_size:
                    raise ValueError("Key too large")
                
                for index, byte in enumerate(key_bytes):
                    self.memory[VirtualMachine.key_start_address + index] = byte

                self.stack.push(VirtualMachine.key_start_address)
                self.stack.push(len(key_bytes))
                self.registers["PC"] = self.registers["PC"] +1
                self.registers["R_STATE"] = 0
        except: 
            print("Error")
            self.registers["R_STATE"] = 1
    
    def aes_encrypt(self):
        key_len = self.stack.pop()
        key_start = self.stack.pop()
        text_len = self.stack.pop()
        text_start = self.stack.pop()

        key = bytes(self.memory[key_start:key_start+key_len])
        text = bytes(self.memory[text_start:text_start+text_len])

        iv, ciphertext = aes_encrypt_bytes(text, key)
        full_data = iv + ciphertext
        

        for i in range(len(full_data)):
            self.memory[VirtualMachine.ciphertext_start_address + i] = full_data[i]

        
        self.stack.push(self.ciphertext_start_address)
        self.stack.push(len(full_data))
        
        self.registers["PC"] = self.registers["PC"] +1
        self.registers["R_STATE"] = 0
    
    def to_bitmap(self):
        ciphertext_len = self.stack.pop()
        ciphertext_start = self.stack.pop()

        data = self.memory[ciphertext_start:ciphertext_start + ciphertext_len]

        while len(data) %3 != 0:
            data.append(0)

        num_pixels = len(data) // 3
        size = ceil(sqrt(num_pixels))

        pixels_needed = size*size*3
        data += [0] * (pixels_needed - len(data))

        img = Image.new('RGB', (size, size))

        pixels = [tuple(data[i:i+3]) for i in range(0, len(data), 3)]

        img.putdata(pixels)
        self.bitmap_image = img 
        print(f"Color bitmap created: {size}X{size}")
        self.registers["PC"] = self.registers["PC"] +1
    
    def save_image(self, path):
        self.registers["PC"] = self.registers["PC"] +1
        if hasattr(self, 'bitmap_image') and self.bitmap_image is not None:
            try:
                self.bitmap_image.save(path)
                print(f"Image saved successfully at {path}")

            except Exception as e: 
                print(f"Error saving image: {e}")
                self.registers["R_STATE"] = 1

        else:
            print("No image to save. Please generate bitmap first")
            self.registers["R_STATE"] = 1

    def load_image(self, path):
        try: 
            self.bitmap_image = Image.open(path)
            print(f"Image loaded successfully from {path}")
            self.registers["PC"] = self.registers["PC"] +1
            self.registers["R_STATE"] = 0 

        except: 
            print("Error loading image")
            self.registers["R_STATE"] = 1

    def extract_from_bitmap(self):
        if not hasattr(self, 'bitmap_image') or self.bitmap_image is None:
            print("Error: No image loaded to extract from.")
            self.registers["R_STATE"] = 1
            return

        pixels = list(self.bitmap_image.getdata())
        
        extracted_data = []
        for pixel in pixels:
            extracted_data.extend(pixel)
        
        max_ciphertext_bytes = self.ciphertext_size
        
        ciphertext_bytes = extracted_data[:max_ciphertext_bytes]
        
        current_data_len = len(ciphertext_bytes) 
        actual_data_len = current_data_len
        
        for i in range(current_data_len - 1, -1, -1): # El bucle ahora solo itera sobre los bytes existentes.
            if ciphertext_bytes[i] != 0:
                # La longitud real es el índice del último byte no nulo + 1
                actual_data_len = i + 1
                break
        
        ciphertext_bytes = ciphertext_bytes[:actual_data_len]

        block_size = 16
        actual_len = len(ciphertext_bytes)
        aligned_len = actual_len - (actual_len % block_size)
        
        if aligned_len == 0:
            print("Error: Extracted data is too short for a single AES block.")
            self.registers["R_STATE"] = 1
            return
            
        ciphertext_bytes = ciphertext_bytes[:aligned_len]

        for i in range(len(ciphertext_bytes)):
            self.memory[self.ciphertext_start_address + i] = ciphertext_bytes[i]
            
        self.stack.push(self.ciphertext_start_address)
        self.stack.push(len(ciphertext_bytes))
        
        print(f"Extracted and aligned {len(ciphertext_bytes)} bytes from bitmap.")
        self.registers["PC"] = self.registers["PC"] +1
        self.registers["R_STATE"] = 0

    def aes_decrypt(self):
        try:
            # Assumes stack order: [key_len, key_start, ciphertext_len, ciphertext_start]
            key_len = self.stack.pop()
            key_start = self.stack.pop()
            ciphertext_len = self.stack.pop()
            ciphertext_start = self.stack.pop()
        except IndexError:
            print("Error: Stack is missing data (Key or Ciphertext pointers/lengths). Cannot decrypt.")
            self.registers["R_STATE"] = 1
            return

        # 1. Validate key size
        if key_len not in (16, 24, 32):
            print(f"Decryption Error: Invalid key length ({key_len} bytes). Must be 16, 24, or 32 bytes for AES.")
            self.registers["R_STATE"] = 1
            return

        # 2. Extract key and full data
        key = bytes(self.memory[key_start:key_start + key_len])
        
        # Ensure ciphertext length is a multiple of 16
        block_size = 16
        # Note: ciphertext_len includes the 16-byte IV.
        min_len = block_size * 2 # Minimum length is IV (16) + 1 block of data (16) = 32
        
        if ciphertext_len < min_len or (ciphertext_len - block_size) % block_size != 0:
            print(f"Advertencia: Longitud de datos cifrados no válida ({ciphertext_len}). Ajustando.")
            if ciphertext_len < min_len:
                print("Decryption Error: Ciphertext too short to contain IV and data.")
                self.registers["R_STATE"] = 1
                return
        
        full_data = bytes(self.memory[ciphertext_start:ciphertext_start + ciphertext_len])

        iv = full_data[:16]
        ciphertext = full_data[16:]
        
        try:
            plaintext_bytes = aes_decrypt_bytes(ciphertext, key, iv)
        except NameError:
            print("Error: 'aes_decrypt_bytes' function not found. Cannot decrypt.")
            self.registers["R_STATE"] = 1
            return
        except Exception as e:
            print(f"Decryption Error: {e}")
            self.registers["R_STATE"] = 1
            return

        if len(plaintext_bytes) > VirtualMachine.text_size:
            print("Error: Decrypted text too large for memory.")
            self.registers["R_STATE"] = 1
            return
            
        for i in range(len(plaintext_bytes)):
            self.memory[VirtualMachine.text_start_address + i] = plaintext_bytes[i]

        self.stack.push(VirtualMachine.text_start_address)
        self.stack.push(len(plaintext_bytes))

        print(f"Successfully decrypted {len(plaintext_bytes)} bytes of data.")
        self.registers["PC"] = self.registers["PC"] +1
        self.registers["R_STATE"] = 0
        
        
    def show_plaintext(self):
        try:
            plaintext_len = self.stack.pop()
            plaintext_start = self.stack.pop()
        
            plaintext_bytes = bytes(self.memory[plaintext_start:plaintext_start+plaintext_len])
            plaintext = plaintext_bytes.decode('utf-8').strip('\x00')
        
            print("\n" + "="*40)
            print("Decrypted Plaintext:")
            print(plaintext)
            print("="*40 + "\n")
            self.registers["PC"] = self.registers["PC"] +1
            self.registers["R_STATE"] = 0
        except IndexError:
            print("Error: Stack is empty. Cannot show plaintext.")
            self.registers["R_STATE"] = 1
        except Exception as e:
            print(f"Error displaying plaintext: {e}")
            self.registers["R_STATE"] = 1




instructions = parse_bmcode_file("/Users/paez1/Downloads/BAUM2/Machine/vm/program.bmcode")
vm = VirtualMachine()
vm.execute(instructions)

instructions_1 = parse_bmcode_file("/Users/paez1/Downloads/BAUM2/Machine/vm/program_reverse.bmcode")
vm_1 = VirtualMachine()
vm_1.execute(instructions_1)
