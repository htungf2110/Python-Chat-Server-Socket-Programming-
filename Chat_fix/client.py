#!/usr/bin/env python3
import socket
import sys
import ast
import time
import os

class ManualChatClient:
    def __init__(self, host, port):
        """Khởi tạo client kết nối thủ công"""
        self.host = host
        self.port = port
        self.sock = None
        self.cookie = None
        self.username = None
        self.last_command = None
    
    def connect(self):
        """Kết nối đến server"""
        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.connect((self.host, self.port))
            print(f"[+] Đã kết nối đến {self.host}:{self.port}")
            return True
        except Exception as e:
            print(f"[!] Lỗi kết nối: {e}")
            return False
    
    def disconnect(self):
        """Ngắt kết nối"""
        if self.sock:
            self.sock.close()
            print("[+] Đã ngắt kết nối")
            self.sock = None
    
    def send_raw_request(self, request_list):
        """
        Gửi yêu cầu thô đến server
        
        Args:
            request_list: Danh sách các thành phần yêu cầu
        """
        if not self.sock:
            print("[!] Chưa kết nối, hãy kết nối trước")
            return None
        
        try:
            # Chuyển đổi danh sách thành chuỗi và gửi
            request_str = str(request_list) + '\n'
            self.sock.send(request_str.encode('utf-8'))
            
            # Nhận phản hồi
            buffer = ""
            while '\n' not in buffer:
                data = self.sock.recv(1024).decode('utf-8')
                if not data:
                    print("[!] Máy chủ đóng kết nối")
                    return None
                buffer += data
            
            line_end = buffer.index('\n')
            response = buffer[:line_end]
            
            # Chuyển phản hồi thành đối tượng Python
            try:
                parsed_response = ast.literal_eval(response)
                return parsed_response
            except:
                return response
            
        except Exception as e:
            print(f"[!] Lỗi gửi yêu cầu: {e}")
            return None
    
    def save_cookie(self, cookie):
        """Lưu cookie đăng nhập"""
        self.cookie = cookie
        print(f"[+] Đã lưu cookie: {cookie}")
    
    def set_username(self, username):
        """Lưu tên người dùng đăng nhập"""
        self.username = username
        print(f"[+] Đã lưu tên người dùng: {username}")
    
    def format_messages(self, messages):
        """Định dạng tin nhắn để hiển thị dễ đọc hơn"""
        if not messages or not isinstance(messages, list):
            return "Không có tin nhắn"
        
        result = "\n===== TIN NHẮN =====\n"
        for msg in messages:
            if len(msg) >= 4:  # Định dạng đầy đủ với thời gian
                sender = msg[0]
                receiver = msg[1]
                content = msg[2]
                timestamp = msg[3]
                read_status = msg[4] if len(msg) > 4 else ""
                
                status_mark = "✓" if read_status == "already" else " "
                if sender == self.username:
                    result += f"Bạn -> {receiver} ({timestamp}): {content}\n"
                else:
                    result += f"{sender} ({timestamp}) {status_mark}: {content}\n"
            else:  # Định dạng rút gọn cho tin nhắn mới
                content = msg[0]
                timestamp = msg[1]
                result += f"Tin nhắn mới ({timestamp}): {content}\n"
        
        return result + "===================="

def clear_screen():
    """Xóa màn hình terminal"""
    os.system('cls' if os.name == 'nt' else 'clear')

def print_banner():
    """In banner của ứng dụng"""
    clear_screen()
    print("╔════════════════════════════════════════════════════╗")
    print("║               CHAT CLIENT THỦ CÔNG                 ║")
    print("║                                                    ║")
    print("║  Công cụ giao tiếp trực tiếp với Chat Server       ║")
    print("╚════════════════════════════════════════════════════╝")

def print_help():
    """In danh sách lệnh có sẵn"""
    print("\n╔════════════════════════════════════════════════════╗")
    print("║                  DANH SÁCH LỆNH                    ║")
    print("╠════════════════════════════════════════════════════╣")
    print("║ 1.  connect <host> <port>      Kết nối đến server  ║")
    print("║ 2.  disconnect                 Ngắt kết nối        ║")
    print("║ 3.  register <user> <pass>     Đăng ký tài khoản   ║")
    print("║ 4.  login <user> <pass>        Đăng nhập           ║")
    print("║ 5.  logout                     Đăng xuất           ║")
    print("║ 6.  online                     Xem user online     ║")
    print("║ 7.  all                        Xem tất cả user     ║")
    print("║ 8.  get <username>             Lấy tin nhắn        ║")
    print("║ 9.  new <username>             Lấy tin nhắn mới    ║")
    print("║ 10. send <user> <message>      Gửi tin nhắn        ║")
    print("║ 11. raw <command>              Gửi lệnh thô        ║")
    print("║ 12. cookie                     Hiển thị cookie     ║")
    print("║ 13. clear                      Xóa màn hình        ║")
    print("║ 14. help                       Hiển thị trợ giúp   ║")
    print("║ 15. exit                       Thoát chương trình  ║")
    print("╚════════════════════════════════════════════════════╝")
    print("\nChú ý: Sau khi đăng nhập, cookie sẽ tự động được lưu")
    print("Bạn có thể sử dụng lệnh rút gọn đã lưu cookie và username\n")

def main():
    client = ManualChatClient("localhost", 8081) # Mặc định kết nối localhost:8081
    
    print_banner()
    print_help() # Hiển thị menu hướng dẫn ngay khi khởi động
    
    while True:
        try:
            cmd = input("\n> ").strip()
            parts = cmd.split()
            
            if not parts:
                continue
            
            if parts[0] == "help" or parts[0] == "h":
                print_help()
            
            elif parts[0] == "connect" or parts[0] == "c":
                if len(parts) >= 3:
                    host = parts[1]
                    port = int(parts[2])
                    client = ManualChatClient(host, port)
                    client.connect()
                elif len(parts) == 1:
                    # Kết nối với giá trị mặc định
                    client.connect()
                else:
                    print("[?] Sử dụng: connect <host> <port>")
                    print("[?] Hoặc gõ connect để kết nối localhost:8081")
            
            elif parts[0] == "disconnect" or parts[0] == "d":
                client.disconnect()
            
            elif parts[0] == "exit" or parts[0] == "quit" or parts[0] == "q":
                client.disconnect()
                print("[+] Tạm biệt!")
                break
            
            elif parts[0] == "register" or parts[0] == "reg":
                if len(parts) >= 3:
                    response = client.send_raw_request(['REG', parts[1], parts[2]])
                    print(f"[*] Phản hồi: {response}")
                else:
                    print("[?] Sử dụng: register <username> <password>")
            
            elif parts[0] == "login" or parts[0] == "l":
                if len(parts) >= 3:
                    response = client.send_raw_request(['LOGIN', parts[1], parts[2]])
                    print(f"[*] Phản hồi: {response}")
                    if isinstance(response, list) and response[0] == "success":
                        client.save_cookie(response[1])
                        client.set_username(parts[1])
                else:
                    print("[?] Sử dụng: login <username> <password>")
            
            elif parts[0] == "logout" or parts[0] == "lo":
                if client.cookie:
                    response = client.send_raw_request(['LOGOUT', client.cookie])
                    print(f"[*] Phản hồi: {response}")
                    if response == "success":
                        client.cookie = None
                        client.username = None
                else:
                    print("[!] Chưa đăng nhập hoặc cookie không hợp lệ")
            
            elif parts[0] == "online" or parts[0] == "o":
                response = client.send_raw_request(['ONLINE'])
                if isinstance(response, list):
                    print("\n===== NGƯỜI DÙNG TRỰC TUYẾN =====")
                    for i, user in enumerate(response, 1):
                        print(f"{i}. {user}")
                    print("================================")
                else:
                    print(f"[*] Phản hồi: {response}")
            
            elif parts[0] == "all" or parts[0] == "a":
                response = client.send_raw_request(['ALL'])
                if isinstance(response, list):
                    print("\n===== TẤT CẢ NGƯỜI DÙNG =====")
                    for i, user in enumerate(response, 1):
                        print(f"{i}. {user}")
                    print("============================")
                else:
                    print(f"[*] Phản hồi: {response}")
            
            elif parts[0] == "get" or parts[0] == "g":
                if client.cookie:
                    if len(parts) >= 2:
                        response = client.send_raw_request(['GET', client.cookie, parts[1]])
                        if isinstance(response, list):
                            formatted = client.format_messages(response)
                            print(formatted)
                        else:
                            print(f"[*] Phản hồi: {response}")
                    else:
                        print("[?] Sử dụng: get <username>")
                else:
                    print("[!] Chưa đăng nhập")
            
            elif parts[0] == "new" or parts[0] == "n":
                if client.cookie:
                    if len(parts) >= 2:
                        response = client.send_raw_request(['NEW', client.cookie, parts[1]])
                        if isinstance(response, list):
                            formatted = client.format_messages(response)
                            print(formatted)
                        else:
                            print(f"[*] Phản hồi: {response}")
                    else:
                        print("[?] Sử dụng: new <username>")
                else:
                    print("[!] Chưa đăng nhập")
            
            elif parts[0] == "send" or parts[0] == "s":
                if client.cookie:
                    if len(parts) >= 3:
                        message = ' '.join(parts[2:])
                        response = client.send_raw_request(['SEND', client.cookie, parts[1], message])
                        print(f"[*] Phản hồi: {response}")
                        if response == "success":
                            print(f"[+] Đã gửi tin nhắn tới {parts[1]}: {message}")
                    else:
                        print("[?] Sử dụng: send <username> <message>")
                else:
                    print("[!] Chưa đăng nhập")
            
            elif parts[0] == "raw" or parts[0] == "r":
                try:
                    raw_command = ' '.join(parts[1:])
                    command_list = ast.literal_eval(raw_command)
                    response = client.send_raw_request(command_list)
                    print(f"[*] Phản hồi: {response}")
                except Exception as e:
                    print(f"[!] Lỗi khi xử lý lệnh thô: {e}")
                    print("[?] Sử dụng: raw [danh_sách] (ví dụ: raw ['ONLINE'])")
            
            elif parts[0] == "cookie" or parts[0] == "ck":
                if client.cookie:
                    print(f"[*] Cookie hiện tại: {client.cookie}")
                    if client.username:
                        print(f"[*] Đăng nhập với username: {client.username}")
                else:
                    print("[!] Chưa đăng nhập hoặc chưa lưu cookie")
            
            elif parts[0] == "clear" or parts[0] == "cls":
                print_banner()
            
            else:
                print(f"[!] Không nhận diện được lệnh: {parts[0]}")
                print("[?] Gõ 'help' hoặc 'h' để xem danh sách lệnh")
        
        except KeyboardInterrupt:
            print("\n[+] Đang thoát...")
            break
        
        except Exception as e:
            print(f"[!] Lỗi: {e}")

if __name__ == "__main__":
    main()