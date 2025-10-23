import sys
import socket

# How many bytes is the word length?
WORD_LEN_SIZE = 2

def usage():
    print("usage: wordclient.py server port", file=sys.stderr)

packet_buffer = b''

def get_next_word_packet(s):
    """
    Return the next word packet from the stream.

    The word packet consists of the encoded word length followed by the
    UTF-8-encoded word.

    Returns None if there are no more words, i.e. the server has hung
    up.
    """

    global packet_buffer

    #confirm two byte header
    while len(packet_buffer) < WORD_LEN_SIZE:
        part = s.recv(5)
        if not part:
            return None if len(packet_buffer) == 0 else None #if packet buffer is empty, then we're done.
        packet_buffer += part

    #parse
    word_length = int.from_bytes(packet_buffer[:WORD_LEN_SIZE], "big")
    total_length = WORD_LEN_SIZE + word_length

    #confirm entire packet is received
    while len(packet_buffer) < total_length:
        part = s.recv(5)
        if not part:
            return None
        packet_buffer += part

    #take out complete packet and remove from buffer
    packet = packet_buffer[:total_length]
    packet_buffer = packet_buffer[total_length:]

    return packet





def extract_word(word_packet):
    """
    Extract a word from a word packet.

    word_packet: a word packet consisting of the encoded word length
    followed by the UTF-8 word.

    Returns the word decoded as a string.
    """
    #read first 2 bytes to get the word size. 
    word_length = int.from_bytes(word_packet[:WORD_LEN_SIZE], "big")
    #take the bytes after the header that match the szie of the word length.
    word_bytes = word_packet[WORD_LEN_SIZE:WORD_LEN_SIZE + word_length]
    return word_bytes.decode()

# Do not modify:

def main(argv):
    try:
        host = argv[1]
        port = int(argv[2])
    except:
        usage()
        return 1

    s = socket.socket()
    s.connect((host, port))

    print("Getting words:")

    while True:
        word_packet = get_next_word_packet(s)

        if word_packet is None:
            break

        word = extract_word(word_packet)

        print(f"    {word}")

    s.close()

if __name__ == "__main__":
    sys.exit(main(sys.argv))



#referneces
    #https://www.reddit.com/r/learnpython/comments/1jqfk0r/python_socket_server_recv_hangs/ 
    #https://realpython.com/python-sockets/#viewing-socket-state
