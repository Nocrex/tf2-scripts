from struct import unpack
import sys
import os.path
import traceback

class PreallocatedBuffer:
    def __init__(self, size):
        self._buffer = bytearray(size)
        self._cursor = 0

    def write(self, data):
        self._buffer[self._cursor:self._cursor+len(data)] = data
        self._cursor += len(data)

    def buffer(self):
        return self._buffer[:self._cursor]

def strip(demo_path, out_path):
    with open(demo_path, "rb") as f:
        data = f.read()
        
    ind = 1072 # end of header
    last = ind
    
    stripped = 0

    out = PreallocatedBuffer(len(data))
    out.write(data[:ind])
    
    while ind < len(data):
        start = ind
        packet_type = data[ind]
        ind += 1
        if packet_type == 7:
            tick, = unpack("<I", data[ind:ind+3] + b"\0")
            ind += 3
        else:
            tick, = unpack("<I", data[ind:ind+4])
            ind += 4

        match packet_type:
            case 1 | 2: # Signon and Message
                ind += 84
                length, = unpack("<I", data[ind:ind+4])
                ind += 4 + length
            case 3: # Synctick
                pass
            case 4: # ConsoleCmd
                length, = unpack("<I", data[ind:ind+4]) # read length of command
                ind += 4
                command = data[ind:ind+length] # get command bytes
                print(f"{tick}: {bytes(command)}")

                ind += length
                stripped += 1
                out.write(data[last:start])
                last = ind
                
            case 5: # UserCmd
                ind += 4
                length, = unpack("<I", data[ind:ind+4])
                ind += 4 + length
            case 6: # DataTable
                length, = unpack("<I", data[ind:ind+4])
                ind += 4 + length
            case 7: # Stop
                pass
            case 8: # StringTable
                length, = unpack("<I", data[ind:ind+4])
                ind += 4 + length

    out.write(data[last:])
    out = out.buffer()

    with open(out_path, "wb") as out_f:
        out_f.write(out)
    return stripped

def main(argv):
    try:
        if len(argv) != 2:
            print(f"Usage: {argv[0]} <demo file>")
            sys.exit()
            
        demo = argv[1]
        name, ext = os.path.splitext(demo)
        out_path = f"{name}_stripped{ext}"
        stripped = strip(demo, out_path)
        
        print(f"{stripped} commands removed")
        print(f"Saved to {out_path}")
    except Exception:
        traceback.print_exc()
    input("Press Enter to exit")

if __name__ == "__main__":
    main(sys.argv)
