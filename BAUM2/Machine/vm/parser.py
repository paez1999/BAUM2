# Program that reads a .bmcode file
def parse_bmcode_file(path):
    with open(path, 'r') as file: 
        lines = file.readlines()

    instructions = []
    for line in lines: 
        line = line.strip() # removes any leading, and trailling whitespaces
        if not line or line.startswith("#"): # removes comments 
            continue
        parts = line.split()
        instr = parts[0] # instruction name (e.g., LOAD_TEXT)
        args = parts[1:] # arguments passed to the instruction
        instructions.append((instr, args))
    
    return instructions

