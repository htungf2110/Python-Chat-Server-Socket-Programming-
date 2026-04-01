import ast
import sys
import socket
import sqlite3
import datetime
import json
import time
from random import randint
import threading
import hashlib

myLock = threading.Lock() # Khoa luong khi co su chuyen luong

class chatDB:
	global ketnoi
	global conn
	t={}
	def __init__(self, path, createNew=False):
		"""Init chatdb     
		Connect to database (at PATH) or create new one if CREATENEW = True
		"""
		self.conn = sqlite3.connect(path,check_same_thread =False)
		self.ketnoi = self.conn.cursor()
		if(createNew):
			self.ketnoi.execute('''CREATE TABLE USERS IF NOT EXISTS USERS
									  (
									  USER 			   TEXT  PRIMARY KEY  NOT NULL,
									  PWS              TEXT    NOT NULL,
									  STATUS           TEXT    NOT NULL)''')
			self.ketnoi.execute('''CREATE TABLE MSGS
									 (
									 Sender              TEXT	NOT NULL,
									 Receiver            TEXT	NOT NULL,
									 Timestamp           TEXT	NOT NULL,
									 Content			 TEXT	NOT NULL,
									 Read            	 TEXT	NOT NULL)''') 
			self.ketnoi.execute('''CREATE TABLE COOKIES
									  (
									  COOKIE             TEXT	PRIMARY KEY	NOT NULL,
									  USER               TEXT	NOT NULL,
									  LAST_ACC           TEXT	NOT NULL)''')
		
		
		#print "Opened database successfully";
		
		# DANG XUAT TAT CA TAI KHOAN DA DANG NHAP O PHIEN LAM VIEC TRUOC
		self.ketnoi.execute("DELETE FROM COOKIES")
		self.ketnoi.execute("update Users set Status='off' ")
		print ("DA LAM SACH COOKIES!")
		
	    
	def start(self):
		"""Start background tasks of chat db.
		
		Background tasks: cookie cleaner
		"""
		'''for cookie_ in self.ketnoi.execute("select Cookie from Cookies").fetchall():
			self.t[cookie_[0]]=time.time()'''
		threading.Thread(target=self.autoClear,args=()).start()
		print ("MO LUONG DON COOKIE THANH CONG!")

		pass
	    
	def stop(self, pwsr):
		"""Stop background tasks of chat db.
		
		Background tasks: cookie cleaner
		"""
		# You have to implement this method
		
		pass
		
	def view(self, pwsr):
		"""Stop background tasks of chat db.
		
		Background tasks: cookie cleaner
		"""
		# You have to implement this method
		if (pwsr != 'OK'): return 'Khong dung pass view' 
		if (pwsr == 'OK'):
			print( "Thoi gian xem du lieu tren server: ",time.strftime("%y-%d-b %H:%M:%S",time.localtime()))
			print ("=============================================")
			print ("========> Du lieu trong database <===========")
			print ("========> Du lieu trong bang USER <==========")
			#myLock.acquire(True)
			data_ = self.conn.execute("SELECT USER, PWS , STATUS from USERS")
			for row in data_:
				print ("TEN DANG NHAP: ",row[0])
				print ("MAT KHAU: ",row[1])
				print ("TRANH THAI: ",row[2])
			#myLock.release()
			print ("========> Du lieu trong bang MSGS <==========")
			#myLock.acquire(True)
			data_ = self.conn.execute("SELECT Sender, Receiver , Timestamp , Content , Read from MSGS")
			for row in data_:
				print ("NGUOI GUI: ",row[0])
				print ("NGUOI NHAN: ",row[1])
				print ("NOI DUNG TIN NHAN: ",row[2])
				print ("THOI GIAN: ",row[3])
				print ("TRANG THAI: ",row[4])
			#myLock.release()
			print ("=========> Du lieu trong bang COOKIES <======")
			#myLock.acquire(True)
			data_ = self.conn.execute("SELECT COOKIE, USER , LAST_ACC from COOKIES")
			for row in data_:
				print ("COOKIE: ",row[0])
				print ("TEN TAI KHOAN: ",row[1])
				print ("THOI GIAN: ",row[2])
			print ("=============================================")
			#myLock.release()
			self.conn.commit()
			return 'DU LIEU XEM O MAY CHU :)'
		
		pass
		

	def autoClear(self):
		"""
		Clear inactive cookie. Timeout = 600
		Should be called in self.start
		"""
		# You have to implement this method
		while True:
			list_logout=[] # Logout when timeout = 600
			myLock.acquire(True)
			# Scan cookies timeout = 600 save into list_logout
			for cookies_ in self.t:
				if(time.time()-self.t[cookies_]>=30):
					list_logout.append(cookies_)
			# kickout acc of list_logout
			for i in list_logout:
				self.logout(i)
				print( "<--Run Auto Clear Cookies KickOut Acc !--> ",time.strftime("%y-%d-b %H:%M:%S",time.localtime()))
			# Clear list_logout
			list_logout = []
			
			#time.sleep(0.05)
			myLock.release()
		pass

	def getOnlineUsers(self):
		"""Get all online users

		Return: list of online users
		"""
		# You have to implement this method
		get_online = ""
		
		for usr in self.ketnoi.execute("select User from Users where Status='on'").fetchall():
			get_online=get_online+"'"+usr[0]+"',"
		if (get_online==''): return '[]'
		get_online=get_online[:len(get_online)-1]
		get_online="["+get_online+"]\n"
		return get_online
		
		pass

	def getAllUsers(self):  
		"""Get all online users

		Return: list of all users
		"""
		# You have to implement this method
		get = ""
		s=""
		
		for usr in self.ketnoi.execute("select User from Users").fetchall() :
			get=get+"'"+usr[0]+"',"
		get=get[:len(get)-1]
		get="["+get+"]\n"
		return get
		
		
		pass

	def getAllMsgs(self, cookie, usr2):
		"""Return all messages between owner of COOKIE and USR2.
		All new messages will be set to be already read.

		Return value:
			+ 'invalid_usr': if usr is invalid
			+ 'invalid_cook': if cookie is invalid
			+ [[sender, receiver, content, time, status],...]
				example: [['manh', 'thanh', 'Hello', '2018-20-06 18:21:26', 'yet']]
		"""
		# You have to implement this method
		
		if(self.ketnoi.execute("select* from Users where User=?",(usr2,)).fetchone()==None):
			return 'invalid_usr'
		get=self.ketnoi.execute("select User from Cookies where Cookie=?",(cookie,)).fetchone()
		if(get==None): return 'invalid_cook'
		list=[]
		print (get[0],"=>",usr2)
		
		for msg in self.ketnoi.execute("select * from Msgs where Sender=? and Receiver=? ",(get[0],usr2,)):
			s = ""
			s = "'"+msg[0]+"', '"+msg[1]+"', '"+msg[2]+"', '"+msg[3]+"', '"+msg[4]+"'"
			list.append(s)
		
		for msg in self.ketnoi.execute("select * from Msgs where Sender=? and Receiver=? ",(usr2,get[0],)):
			s=""
			s = "'"+msg[0]+"', '"+msg[1]+"', '"+msg[2]+"', '"+msg[3]+"', '"+msg[4]+"'"
			list.append(s)
		self.t[cookie]=time.time() 
		s=""
		for i in list:
			s = s+"["+i+"] "
		s = "["+s+"]"
		return s
		
		pass

	def getNewMsgs(self, cookie, frm):
		"""Return all new messages from FRM sending to owner of COOKIE.
		All those new messages will be set to be already read.

		Return value:
			+ 'invalid_usr': if usr is invalid
			+ 'invalid_cook': if cookie is invalid
			+ [[content, time],...]
				example: [['Hello', '2018-20-06 18:21:26']]
		"""
		
		receiver=self.ketnoi.execute("select User from Cookies where Cookie=?",(cookie,)).fetchone()
		if(receiver==None):
			return 'invalid_cook'
		if(self.ketnoi.execute("select User from Users where User=?",(frm,)).fetchone()==None):
			return "invalid_usr"
		self.ketnoi.execute("update Msgs set Read='already' where Sender=? and Receiver=?",(frm,receiver[0],))
		list=[]
		s=""
		for i in self.ketnoi.execute("select Content, Timestamp from Msgs where Sender=? and Receiver=?",(frm,receiver[0],)):
			s = "'"+i[0]+"', '"+i[1]+"'"
			list.append(s)
		self.t[cookie]=time.time() #luu thoi gian hoat dong cua cookie
		s=""
		for i in list:
			s = s+"["+i+"] "
		s = "["+s+"]"
		return s
		# You have to implement this method
		
		pass

	def sendMsg(self, cookie, to, content):
		"""Send message with content CONTENT from owner of COOKIE to TO.

		The time will be set to the current time on server.

		Return value:
			+ 'invalid_usr': if usr is invalid
			+ 'invalid_cook': if cookie is invalid
			+ 'success'
		"""
		
		get=self.ketnoi.execute("select User from Cookies where Cookie=?",(cookie,)).fetchone()
		if(get==None): return 'invalid_cook'
		if(self.ketnoi.execute("select * from Users where User=?",(to,)).fetchone()==None):
			return '[invalid_usr]'
		self.ketnoi.execute("insert into Msgs values(?,?,?,?,?)",(get[0],to,content,time.strftime("%y-%d-%b %H:%M:%S",time.localtime()),'yet',))
		self.conn.commit()
		self.t[cookie]=time.time()
		return '[success]'
		# You have to implement this method
		
		pass

	def register(self, usr, wd):
		"""Register user USR with word WD

		USR must be a 3-10 byte string.
		Return:
			'success': register successfully
			'invalid_usr': failed. The user name is not valid.
			'invalid_': failed. The word is not valid.
		"""
		# You have to implement this method
		
		if(self.ketnoi.execute("select * from Users where User=?",(usr,)).fetchall()!=[]):
			return '[invalid_usr]'
		if(len(usr)<3 or len(usr)>10):
			return 'invalid_'
		self.ketnoi.execute("insert into Users values (?,?,'off')",(usr,hashlib.sha256(wd).hexdigest()))
		self.conn.commit()
		return '[success]'
		
		pass

	def login(self, usr, wd):
		"""Set user USR as logged in.

		Return:
			['success', cookie]: login successfully. Cookie is a string specify the session.
			'invalid_usr': login failed because of invalid user name.
			'invalid_wd': login failed because of wrong word.
		"""
		# You have to implement this method
		
		get=self.ketnoi.execute("select * from Users where User=?",(usr,)).fetchone()
		if(get==None):
			return '[invalid_usr]'
		if(get[1]!=hashlib.sha256(wd).hexdigest()):
			return '[invalid_wd]'
		while(1):
			a=randint(10**15,10**16-1)
			if(self.ketnoi.execute("select cookie from Cookies where Cookie=?",(str(a),)).fetchall()==[]):
				break
		self.ketnoi.execute("insert into Cookies values(?,?,?)",(str(a),usr,time.strftime("%y-%d-b %H:%M:%S",time.localtime()),))
		self.ketnoi.execute("update Users set Status='on' where User=?",(usr,))
		self.conn.commit()
		self.t[str(a)]=time.time()
		print (self.t)
		return "['success','"+str(a)+"']"
		
		pass

	def logout(self, cookie):
		"""Set owner of cookie as logged out
		Remove cookie from database

		Return:
			'success': log-out successfully
			'invalid': log-out failed. The cookie does not exist.
		"""
		# You have to implement this method
		
		get =""
		get=self.ketnoi.execute("select* from Cookies where Cookie=?",(cookie,)).fetchone()
		if(get==None):
			return '[invalid]'
		self.ketnoi.execute("update Users set Status='off' where User=?",(get[1],))
		self.ketnoi.execute("delete from Cookies where Cookie=?",(cookie,))
		self.conn.commit()
		del self.t[cookie]
		return '[success]'
		
		pass
		
	


class ThreadedServer:
	def __init__(self, host, port):
		self.host = host
		self.port = port
		self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
		self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
		self.sock.bind((self.host, self.port))
		print ("SERVER DA HOAT DONG SAN SANG LAM VIEC!")

	def listen(self, maxClient):
		self.sock.listen(maxClient)
		dem = 0
		while True:
			client, address = self.sock.accept()
			dem = dem + 1
			print ("KET NOI THU ",dem," DEN SERVER!")
			threading.Thread(target=self.listenToClient,args=(client, address)).start()
			
			
			
	def listenToClient(self, client, address):
		recvBuf = ''
		while True:
			data = self.recvLine(client, recvBuf)
			print( data)
			try:
				s = ast.literal_eval(data)
				Check_chuyendoi = "True"
			except:
				Check_chuyendoi = "False"
			
			myLock.acquire(True)
			if ( (Check_chuyendoi == "True") and ((type(s) == tuple) or (type(s) == list))):
				request = ast.literal_eval(data)
				if ((request[0]=='ONLINE') or 
					(request[0]=='ALL') or
					(request[0]=='GET') or
					(request[0]=='NEW') or
					(request[0]=='SEND') or
					(request[0]=='REG') or 
					(request[0]=='LOGIN') or
					(request[0]=='LOGOUT') or
					(request[0]=='VIEW')
					): response = self.processRequest(request)
				else:
					response = "Lenh ban gui len server khong ton tai! Vui long lien he :tranquanglinh123@gmail.com !"
			else : response = "Lenh ban gui len server khong ton tai! Vui long lien he :tranquanglinh123@gmail.com !"
			myLock.release()
			
				# convert any type of response to string representation
			data = str(response)
			try:
				client.send((str(data) + '\n').encode('utf-8'))
			except Exception as err:
				client.close()
					
				return  

	def recvLine(self, client, recvBuf):  # receive line from client
		while '\n' not in recvBuf:
			try:
				data = client.recv(1024)
				if data:
					recvBuf += data
				# else:
				#     return [False, 'disconnected']
			except:
				client.close()
				return [False, 'error']
		lineEnd = recvBuf.index('\n')
		data = recvBuf[:lineEnd]
		recvBuf = recvBuf[lineEnd+1:]
		return data

	def processRequest(self, request):
		global chatdb
		"""Process a request of a client
		
		A request is in the form:
			['ONLINE'] => getOnlineUsers
			['ALL'] => getAllUsers
			['GET', cookie, usr2] => getAllMsgs
			['NEW', cookie, frm] => getNewMsgs
			['SEND', cookie, to, content] => sendMsg
			['REG', usr, wd] => register
			['LOGIN', usr, wd] => login
			['LOGOUT', cookie] => logout
		"""
		# You have to implement this method
		if(request[0]=='ONLINE'): return chatdb.getOnlineUsers()
		if(request[0]=='ALL'): return chatdb.getAllUsers()
		if(request[0]=='GET'): return chatdb.getAllMsgs(request[1],request[2])
		if(request[0]=='NEW'): return chatdb.getNewMsgs(request[1],request[2])
		if(request[0]=='SEND'):  return chatdb.sendMsg(request[1],request[2],request[3])
		if(request[0]=='REG'): return chatdb.register(request[1],request[2])
		if(request[0]=='LOGIN'): return chatdb.login(request[1],request[2])
		if(request[0]=='LOGOUT'): return chatdb.logout(request[1])
		if(request[0]=='VIEW'): return chatdb.view(request[1]) 
		pass


chatdb = None
if __name__ == "__main__":
	if len(sys.argv) != 4:
		print ("Usage: %s <port> <dbFile> <createNew>" % sys.argv[0])
		print ("Example: %s 8081 chat.sqlite new" % sys.argv[0])
		exit(1)
	port = int(sys.argv[1])
	dbFile = sys.argv[2]
	createNew = sys.argv[3]
	if createNew == 'new':
		createNew = True
	else:
		createNew = False
	chatdb = chatDB(dbFile, createNew)
	print ("DATABASE DA KET NOI THANH CONG!")
	chatdb.start()
	ThreadedServer('localhost', port).listen(10)