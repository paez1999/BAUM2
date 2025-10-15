from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad

def aes_decrypt_bytes(ciphertext, key, iv):
    cipher = AES.new(key, AES.MODE_CBC, iv)
    decrypted_padded_data = cipher.decrypt(ciphertext)
    plaintext = unpad(decrypted_padded_data, AES.block_size, 'pkcs7')
    return plaintext
    


