class hValue:
    def __init__(self, lines, name, default=-1):
        self.value = default
        self.size = default
        self.type = default
        self.signed = False
        
        if name != "":
            for line in lines:
                findPosition = line.find(name)
                if findPosition == -1:
                    continue
                line = line[findPosition+len(name):].lstrip()

                findPosition = line.find("ECU_")
                if findPosition != 0:
                    continue
                line = line[findPosition+4:]

                findPosition = line.find("TABLE")
                if findPosition == -1:
                    findPosition = line.find("AXIS")
                    if findPosition == -1:
                        findPosition = line.find("VALUE_")
                        if findPosition == -1:
                            findPosition = line.find("SIZE")
                            if findPosition == -1:
                                self.setError(-2)
                                return
                            self.type = 4
                            line = line[findPosition+4:]
                        else:
                            self.type = 3
                            line = line[findPosition+6:]
                    else:
                        self.type = 2
                        line = line[findPosition+4:]
                else:
                    self.type = 1
                    line = line[findPosition+5:]

                if line[:1] == "8":
                    line = line[1:]
                    self.size = 1
                elif line[:2] == "16":
                    line = line[2:]
                    self.size = 2
                elif line[:5] == "UBYTE":
                    line = line[5:]
                    self.size = 1
                elif line[:5] == "SBYTE":
                    line = line[5:]
                    self.size = 1
                    self.signed = True
                elif line[:5] == "UWORD":
                    line = line[5:]
                    self.size = 2
                elif line[:5] == "SWORD":
                    line = line[5:]
                    self.size = 2
                    self.signed = True
                elif line[:4] == "UINT":
                    line = line[4:]
                    self.size = 4
                elif line[:4] == "SINT":
                    line = line[4:]
                    self.size = 4
                    self.signed = True
                else:
                    self.setError(-3)
                    return

                findPosition = line.find("(")
                if findPosition == -1:
                    self.setError(-4)
                    return
                line = line[findPosition+1:]

                findPosition = line.find(")")
                if findPosition == -1:
                    self.setError(-5)
                    return
                line = line[:findPosition]

                if line.find("0x") == 0:
                    self.value = int(line, base=16)
                else:
                    self.value = int(line)
                    
                return

    def setError(self, error):
        self.value = error
        self.size = error
        self.type = error
