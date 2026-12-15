import sys

tokens = []
ind = 0
line = 1
exit_code = 0
cap = 0
file_contents = ""
cur=0
output=""
Nodes=[]
input=""
isornot=0

class TreeNode:
    def __init__(self, val, left=None, right=None):
        self.val = val      
        self.left = left    
        self.right = right  
        
class Environment:

    def __init__(self):
        self.my_map = {}
    def define(self,name,val):
        self.my_map[name]=val
    def get(self,name):
        if name in self.my_map:
            return self.my_map[name]
        else:
            return None
env=Environment()

def addToken(s):
    global tokens
    tokens.append(s)


def match(c):
    global ind, file_contents
    ind += 1
    if ind >= cap:
        return False
    elif file_contents[ind] == c:
        return True
    ind -= 1
    return False


def peek():
    global file_contents, ind, cap
    if ind == cap:
        return "\0"
    return file_contents[ind]

def isAlpha_():
    if "A"<=peek()<='Z' or "a"<=peek()<="z" or peek()=='_':
        return True
    return False
    
def isAlpha_num():
    if isAlpha_() or "0"<=peek()<="9" or peek()=='_':
        return True
    return False
    
def string():
    global exit_code, file_contents, ind, cap, line
    ind += 1 
    start = ind
    while peek() != '"' and ind < cap:
        if peek() == "\n":
            line += 1
        ind += 1
    if ind == cap:
        print(f"[line {line}] Error: Unterminated string.", file=sys.stderr)
        exit_code = 65
        return
    val = file_contents[start:ind]
    addToken(f'STRING "{val}" {val}')

def number():
    global exit_code, file_contents, ind, cap, line 
    start = ind
    while "0"<=peek()<="9" and ind < cap:
        if peek() == "\n":
            line += 1
        ind += 1
    if peek()=='.':
        if ind!= cap-1 and "0"<=file_contents[ind+1]<="9":
            ind+=1
            while "0"<=peek()<="9" and ind < cap:
                if peek() == "\n":
                    line += 1
                ind += 1
    val=file_contents[start:ind]
    ind-=1
    addToken(f'NUMBER {val} {float(val)}')
    
def identifier():
    global exit_code, file_contents, ind, cap, line 
    start = ind
    while isAlpha_num()  and ind < cap:
        if peek() == "\n":
            line += 1
        ind += 1
    val=file_contents[start:ind]
    ind-=1
    key_list=["and","class","else","false","for","fun","if","nil","or","print","return","super","this","true","var","while"]
    if val in key_list:
        val_cap=val.upper()
        addToken(f"{val_cap} {val} null")
    else:
        addToken(f"IDENTIFIER {val} null")
        
def match_(took):
    global tokens,cur
    if cur>=len(tokens):
        return False
    cc=tokens[cur].split(" ")
    if  cc[0]== took:
        return True
    else:
        return False
def match_1():
    global tokens,cur
    if cur>=len(tokens)-1:
        return "\0"
    cc=tokens[cur+1].split(" ")
    return cc[0]
    
def module():
    global tokens,cur,output
    cc=tokens[cur].split(" ")
    siz=len(cc)
    rsiz=(siz-1)//2
    an=" ".join(cc[rsiz+1:])
    output=output+an
    if cc[0]=="NUMBER":
        return float(cc[-1])
    elif cc[0]=="IDENTIFIER":
        return cc[1]
    return an
        
def mod():
    global tokens,cur,output
    cc=tokens[cur].split(" ")
    output=output+"("+cc[-2]+" "
    return cc[-2]
    
def primary():
    global tokens, cur, output, exit_code
    n1=""
    if match_("FALSE"):
        output=output+"false"
        n1=TreeNode(False)
    elif match_("TRUE"):
        output=output+"true"
        n1=TreeNode(True)
    elif match_("NIL"):
        output=output+"nil"
        n1=TreeNode("nil")
    elif match_("STRING") or match_("NUMBER"):
        anr=module()
        if isinstance(anr,float):
            n1=TreeNode(anr)
        else:
            n1=TreeNode(anr)
    elif match_("LEFT_PAREN"):
        clen = len(output)
        cur += 1         
        n1=assignment()       
        cur += 1
        if not match_("RIGHT_PAREN"):
            exit_code=65
            print(f"[line 1] Error unexpected character .", file=sys.stderr)
        output = output[:clen] + "(group " + output[clen:] + ")"
    elif match_("IDENTIFIER"):
        anry=module()
        listy=["IDENTIFIER",anry]
        n1=TreeNode(listy)
    else:
        exit_code=65
        print(f"[line 1] Error unexpected character .", file=sys.stderr)
    return n1
    
def unary():
    global tokens, cur, output,input
    n1=""
    if match_("BANG") or match_("MINUS"):
        anr=mod()
        if anr == "-":
            anr="--"
        cur+=1
        right=unary()
        output=output+")"
        n1=TreeNode(anr,None,right)
    else:
        n1=primary()
    return n1
    
def factor():
    global tokens, cur, output
    start = len(output)
    lef=unary()
    n1=lef
    if exit_code!=0:
        return 
    while match_1() in ("STAR", "SLASH"):
        cur += 1  
        op = tokens[cur].split(" ")[1]
        cur += 1  
        left = output[start:]
        output = output[:start] + f"({op} {left} "
        right=unary()
        n1=TreeNode(op,n1,right)
        if exit_code != 0:
            return
        output += ")"
    return n1
    
def addo():
    global tokens, cur, output
    start = len(output)
    lef=factor()
    n1=lef
    if exit_code!=0:
        return
    while match_1() in ("PLUS", "MINUS"):
        cur += 1  
        op = tokens[cur].split(" ")[1]
        cur += 1  
        left = output[start:]
        output = output[:start] + f"({op} {left} "
        right=factor()
        n1=TreeNode(op,n1,right)
        if exit_code != 0:
            return
        output += ")"
    return n1
    
def comparison():
    global tokens, cur, output
    start = len(output)
    lef=addo()
    n1=lef
    if exit_code!=0:
        return
    while match_1() in ("LESS_EQUAL", "GREATER_EQUAL","LESS", "GREATER" ):
        cur += 1  
        op = tokens[cur].split(" ")[1]
        cur += 1  
        left = output[start:]
        output = output[:start] + f"({op} {left} "
        right=addo()
        n1=TreeNode(op,n1,right)
        if exit_code != 0:
            return
        output += ")"
    return n1
    
def equality():
    global tokens, cur, output
    start = len(output)
    lef=comparison()
    n1=lef
    if exit_code!=0:
        return
    while match_1() in ("EQUAL_EQUAL", "BANG_EQUAL" ):
        cur += 1  
        op = tokens[cur].split(" ")[1]
        cur += 1  
        left = output[start:]
        output = output[:start] + f"({op} {left} "
        right=comparison()
        n1=TreeNode(op,n1,right)
        if exit_code != 0:
            return
        output += ")"
    return n1
    
def logic_and():
    global tokens, cur, output
    start = len(output)
    lef=equality()
    n1=lef
    if exit_code!=0:
        return
    while match_1() =="AND":
        cur += 1  
        op = tokens[cur].split(" ")[1]
        cur += 1  
        left = output[start:]
        output = output[:start] + f"({op} {left} "
        right=equality()
        n1=TreeNode(op,n1,right)
        if exit_code != 0:
            return
        output += ")"
    return n1
    
def logic_or():
    global tokens, cur, output
    start = len(output)
    lef=logic_and()
    n1=lef
    if exit_code!=0:
        return
    while match_1() == "OR":
        cur += 1  
        op = tokens[cur].split(" ")[1]
        cur += 1  
        left = output[start:]
        output = output[:start] + f"({op} {left} "
        right=logic_and()
        n1=TreeNode(op,n1,right)
        if exit_code != 0:
            return
        output += ")"
    return n1
    
def assignment():
    global tokens, cur, output
    start = len(output)
    lef=logic_or()
    n1=lef
    if exit_code!=0:
        return
    if match_1() == "EQUAL":
        cur += 1  
        op = tokens[cur].split(" ")[1]
        cur += 1  
        right=assignment()
        n1=TreeNode(op,n1,right)
        if exit_code != 0:
            return
    return n1
    
def vardec():
    global cur,exit_code
    nodi=equality()
    cur+=1
    initi=TreeNode("nil")
    if match_("EQUAL"):
        cur+=1
        initi=assignment()
        cur+=1
    n1=TreeNode("VAR",nodi,initi)
    if exit_code != 0:
        return
    if not match_("SEMICOLON"):
        exit_code=65
        return 
    return n1
    
def statement():
    global cur,exit_code, tokens
    if match_("PRINT"):
        cur+=1
        if match_("SEMICOLON"):
            exit_code=65
            return 
        n2=assignment()
        n1=TreeNode("PRINT",None,n2)
        if exit_code != 0:
            return
        cur+=1
        if not match_("SEMICOLON"):
            exit_code=65
            return 
        return n1
    elif match_("LEFT_BRACE"):
        blist=[]
        cur+=1
        while not match_("RIGHT_BRACE") and len(tokens)!=cur:
            blist.append(declaration())
            cur+=1
        if not match_("RIGHT_BRACE"):
            exit_code=65
            return
        n1=TreeNode(blist)
        return n1
    elif match_("IF"):
        cur+=1
        if not match_("LEFT_PAREN"):
            exit_code=65
            return
        cur+=1
        val=assignment()
        cur+=1
        if not match_("RIGHT_PAREN"):
            exit_code=65
            return
        cur+=1
        lef=statement()
        righ=None

        if match_1()=="ELSE":
            cur+=1
            cur+=1
            righ=statement()
            
        n1=TreeNode(val,lef,righ)
        return n1
    elif match_("WHILE"):
        cur+=1
        if not match_("LEFT_PAREN"):
            exit_code=65
            return
        cur+=1
        lef=assignment()
        cur+=1
        if not match_("RIGHT_PAREN"):
            exit_code=65
            return
        cur+=1
        righ=statement()
        n1=TreeNode("while",lef,righ)
        return n1
    elif match_("FOR"):
        cur+=1
        if not match_("LEFT_PAREN"):
            exit_code=65
            return
        cur+=1
        initializer=None
        if match_("SEMICOLON"):
            initializer=None
        elif match_("VAR"):
            cur+=1
            initializer=vardec()
        else:
            initializer=statement()
        if not match_("SEMICOLON"):
            exit_code=65
            return
        cur+=1
        condition=None
        if not match_("SEMICOLON"):
            condition=assignment()
            cur+=1
        if not match_("SEMICOLON"):
            exit_code=65
            return
        cur+=1
        update=None
        if not match_("RIGHT_PAREN"):
            update=assignment()
            cur+=1
        if not match_("RIGHT_PAREN"):
            exit_code=65
            return
        cur+=1
        body=statement()
        n1=TreeNode([condition,update],initializer,body)
        return n1
    else:
        n1=assignment()
        if exit_code != 0:
            return
        cur+=1
        if not match_("SEMICOLON"):
            exit_code=65
            return 
        return n1
        
def parse():
    global cur,Nodes,exit_code
    Nodes.append(equality())
    cur+=1
    if cur< len(tokens):
        if exit_code != 0:
            return
        parse()
        
def declaration():
    global cur,exit_code 
    if match_("VAR"):
        cur+=1
        return vardec()
    return statement()
    
def parse_up():
    global cur,Nodes,exit_code
    Nodes.append(declaration())
    if exit_code != 0:
        exit(exit_code)
    cur+=1
    if cur< len(tokens):
        if exit_code != 0:
            return
        parse_up()
        
def traverse(node,envy=None):
    global isornot, exit_code,env
    if node==None:
        return
    elif isinstance(node.val,list) and isinstance(node.val[0],str):
        tempo=env.get(node.val[1])
        if envy!=None:
            for env1 in envy:
                tempot=env1.get(node.val[1])
                if tempot!=None or str(tempot)!="None":
                    tempo=env1.get(node.val[1])
        if tempo==None and str(tempo)=="None":
            exit_code=70
            return
        return tempo
    elif isinstance(node.val,int) or isinstance(node.val,float):
        return node.val
    elif node.val == "=":
        lef=node.left.val[1]
        righ=traverse(node.right,envy)
        flagy=0
        if envy!=None:
            for env1 in reversed(envy):
                if env1.get(lef)!=None or str(env1.get(lef))!="None":
                    env1.define(lef,righ)
                    flagy=1
                    break
        if flagy==0:
            env.define(lef,righ)
        return righ
        
    elif node.val== "or":
        if exit_code!=0:
            return
        lef=traverse(node.left,envy)
        if exit_code!=0:
            return
        if lef=="nil" or lef==False:
            lef=False
        else:
            return lef
        righ=traverse(node.right,envy)
        if righ=="nil" or righ==False:
            righ=False
        else:
            return righ
        return lef or righ
        
    elif node.val== "and":
        if exit_code!=0:
            return
        lef=traverse(node.left,envy)
        if exit_code!=0:
            return
        if lef=="nil" or lef==False:
            lef=False
            return lef
        else:
            lef=True
        righ=traverse(node.right,envy)
        if righ=="nil" or righ==False:
            righ=False
        else:
            return righ
        return lef and righ
        
    elif node.val == "==":
        if exit_code!=0:
            return
        lef=traverse(node.left,envy)
        righ=traverse(node.right,envy)
        if exit_code!=0:
            return
        if lef=="nil":
            lef=False
        if righ=="nil":
            righ=False
        return lef==righ
    elif node.val == "!=":
        if exit_code!=0:
            return
        lef=traverse(node.left,envy)
        righ=traverse(node.right,envy)
        if exit_code!=0:
            return
        if lef=="nil":
            lef=False
        if righ=="nil":
            righ=False
        return lef!=righ
    elif node.val == ">=":
        if exit_code!=0:
            return
        lef=traverse(node.left,envy)
        righ=traverse(node.right,envy)
        if exit_code!=0:
            return
        if not isinstance(righ,float) or not isinstance(lef,float):
            exit_code=70
            return None
        if lef=="nil":
            lef=False
        if righ=="nil":
            righ=False
        return lef>=righ
    elif node.val == "<=":
        if exit_code!=0:
            return
        lef=traverse(node.left,envy)
        righ=traverse(node.right,envy)
        if exit_code!=0:
            return
        if not isinstance(righ,float) or not isinstance(lef,float):
            exit_code=70
            return None
        if lef=="nil":
            lef=False
        if righ=="nil":
            righ=False
        return lef<=righ
    elif node.val == ">":
        if exit_code!=0:
            return
        lef=traverse(node.left,envy)
        righ=traverse(node.right,envy)
        if exit_code!=0:
            return
        if not isinstance(righ,float) or not isinstance(lef,float):
            exit_code=70
            return None
        if lef=="nil":
            lef=False
        if righ=="nil":
            righ=False
        return lef>righ
    elif node.val == "<":
        if exit_code!=0:
            return
        lef=traverse(node.left,envy)
        righ=traverse(node.right,envy)
        if exit_code!=0:
            return
        if not isinstance(righ,float) or not isinstance(lef,float):
            exit_code=70
            return None
        if lef=="nil":
            lef=False
        if righ=="nil":
            righ=False
        return lef<righ
    elif node.val == "+":
        if exit_code!=0:
            return
        lef=traverse(node.left,envy)
        righ=traverse(node.right,envy)
        if exit_code!=0:
            return
        if lef=="nil":
            lef=False
        if righ=="nil":
            righ=False
        if not ((isinstance(righ,float) and isinstance(lef,float)) or (isinstance(righ,str) and isinstance(lef,str))) :
            exit_code=70
            return None
        return lef+righ
    elif node.val == "-":
        if exit_code!=0:
            return
        lef=traverse(node.left,envy)
        righ=traverse(node.right,envy)
        if exit_code!=0:
            return
        if not isinstance(righ,float) or not isinstance(lef,float):
            exit_code=70
            return None
        if lef=="nil":
            lef=False
        if righ=="nil":
            righ=False
        return lef-righ
    elif node.val == "*":
        if exit_code!=0:
            return
        lef=traverse(node.left,envy)
        righ=traverse(node.right,envy)
        if exit_code!=0:
            return
        if not isinstance(righ,float) or not isinstance(lef,float):
            exit_code=70
            return None
        if lef=="nil":
            lef=False
        if righ=="nil":
            righ=False
        return lef*righ
    elif node.val == "/":
        if exit_code!=0:
            return
        lef=traverse(node.left,envy)
        righ=traverse(node.right,envy)
        if not isinstance(righ,float) or not isinstance(lef,float):
            exit_code=70
            return None
        if exit_code!=0:
            return
        if lef=="nil":
            lef=False
        if righ=="nil":
            righ=False
        return lef/righ
    elif node.val =='!':
        righ = traverse(node.right,envy)
        if exit_code!=0:
            return
        return righ is False or righ == "nil" or righ is None
    elif node.val =="--":
        righ=traverse(node.right,envy)
        if not isinstance(righ,float):
            exit_code=70
            return None
        if righ=="nil":
            righ=False
        return -righ
    else:
        return node.val
        
def evaln(node,env1):
    global Nodes, input, isornot, exit_code,env 
    val=""
    if node.val!="PRINT":
        val=traverse(node,env1)
    if exit_code!=0:
        return
    if node.val in (True,False,"!",">","<",">=","<=","==","!=","or","and"):
        if val==True and str(val)=="True":
            val="true"
        elif val==False and str(val)=="False":
            val="false"
    if isinstance(val,float):
        if abs(val-round(val))<1e-6:
            val=int(val)
    if node.val=="PRINT":
        valley=traverse(node.right,env1)
        if exit_code!=0:
            exit(exit_code)
        if isinstance(valley,float):
            if abs(valley-round(valley))<1e-6:
                valley=int(valley)
        elif isinstance(valley,bool):
            tempst=str(valley).lower()
            valley=tempst
        print(valley)
    elif node.val=="VAR":
        namen=node.left.val[1]
        valuey=traverse(node.right,env1)
        env1[-1].define(namen,valuey)
    elif isinstance(node.val,TreeNode):
        valley=traverse(node.val,env1)
        if valley:
            evaln(node.left,env1)
        else:
            if isinstance(node.right,TreeNode):
                evaln(node.right,env1)
                
    elif isinstance(node.val,list) and not isinstance(node.val[0],str) and node.left==None and node.right==None:
        enva=Environment()
        env1.append(enva)
        for nd in node.val:
            evaln(nd,env1) 
        env1.pop(-1)
        
    elif isinstance(node.val,list) and isinstance(node.val[0],TreeNode)  :
        if node.left !=None:
            evaln(node.left,env1)
        while(traverse(node.val[0],env1)):
            if node.right!=None:
                evaln(node.right,env1)
            if node.val[1]!=None:
                traverse(node.val[1],env1)
            
    elif node.val=="while":
        while(traverse(node.left,env1)):
            evaln(node.right,env1)
    
    else:
        input=input+str(val)
        
def eval(node):
    global Nodes, input, isornot, exit_code,env 
    val=""
    if node.val!="PRINT" :
        val=traverse(node)
    if exit_code!=0:
        return
    if node.val in (True,False,"!",">","<",">=","<=","==","!=","or","and"):
        if val==True and str(val)=="True":
            val="true"
        elif val==False and str(val)=="False":
            val="false"
    if isinstance(val,float):
        if abs(val-round(val))<1e-6:
            val=int(val)
    if node.val=="PRINT":
        valley=traverse(node.right)
        if exit_code!=0:
            exit(exit_code)
        if isinstance(valley,float):
            if abs(valley-round(valley))<1e-6:
                valley=int(valley)
        elif isinstance(valley,bool):
            tempst=str(valley).lower()
            valley=tempst
        print(valley)
    elif node.val=="VAR":
        namen=node.left.val[1]
        valuey=traverse(node.right)
        env.define(namen,valuey)
    elif isinstance(node.val,TreeNode):
        valley=traverse(node.val)
        if valley:
            eval(node.left)
        else:
            if isinstance(node.right,TreeNode):
                eval(node.right)
                
    elif isinstance(node.val,list) and not isinstance(node.val[0],str)and node.left==None and node.right==None:
        envy=[]
        enva=Environment()
        envy.append(enva)
        for nd in node.val:
            evaln(nd,envy)
        envy.pop(-1)
        
    elif isinstance(node.val,list) and isinstance(node.val[0],TreeNode) :
        if node.left !=None:
            eval(node.left)
        while(traverse(node.val[0])):
            eval(node.right)
            traverse(node.val[1])
            
    elif node.val=="while":
        while(traverse(node.left)):
            eval(node.right)          
     
    else:
        input=input+str(val)
def evaluate():
    global Nodes
    for node in Nodes:
        eval(node)
        
def scan(c):
    global exit_code, file_contents, ind, cap, line
    match c:
        case "(":
            addToken("LEFT_PAREN ( null")
        case ")":
            addToken("RIGHT_PAREN ) null")
        case "{":
            addToken("LEFT_BRACE { null")
        case "}":
            addToken("RIGHT_BRACE } null")
        case ",":
            addToken("COMMA , null")
        case ".":
            addToken("DOT . null")
        case "-":
            addToken("MINUS - null")
        case "+":
            addToken("PLUS + null")
        case ";":
            addToken("SEMICOLON ; null")
        case "*":
            addToken("STAR * null")
        case "!":
            addToken("BANG_EQUAL != null" if match("=") else "BANG ! null")
        case "=":
            addToken("EQUAL_EQUAL == null" if match("=") else "EQUAL = null")
        case "<":
            addToken("LESS_EQUAL <= null" if match("=") else "LESS < null")
        case ">":
            addToken("GREATER_EQUAL >= null" if match("=") else "GREATER > null")
        case "/":
            if match("/"):
                while peek() != "\n" and ind < cap:
                    ind += 1
                if peek() == "\n":
                    ind -= 1
            else:
                addToken("SLASH / null")
        case " " | "\t" | "\r":
            pass
        case "\n":
            line += 1
        case '"':
            string()
        case "0"|"1"|"2"|"3"|"4"|"5"|"6"|"7"|"8"|"9":
        	number()
        case _:
            
            if isAlpha_():
                identifier()
            else:
                print(f"[line {line}] Error: Unexpected character: {c}", file=sys.stderr)
                exit_code = 65

def main():
    if len(sys.argv) < 3:
        print("Usage: ./your_program.sh tokenize <filename>", file=sys.stderr)
        exit(1)

    command = sys.argv[1]
    filename = sys.argv[2]

    if command != "tokenize" and command!="parse" and command!="evaluate" and command!="run":
        print(f"Unknown command: {command}", file=sys.stderr)
        exit(1)

    global tokens, ind, line, exit_code, cap, file_contents,output,input
    with open(filename) as file:
        file_contents = file.read()

    tokens = []
    ind = 0
    line = 1
    exit_code = 0
    input=""
    
    if file_contents:
        cap = len(file_contents)
        while ind < cap:
            scan(file_contents[ind])
            ind += 1
    if command == "parse":
        if exit_code != 0:
            exit(exit_code)
        parse()
        if exit_code != 0:
            exit(exit_code)
        print(output)
    elif command=="evaluate":
        parse()
        evaluate()
        if exit_code==0:
            print(input)
        else:
            exit(exit_code)
    elif command=="run":
        parse_up()
        evaluate()
        
    else:
        for token in tokens:
            print(token)
        print("EOF  null")

    if exit_code != 0:
        exit(exit_code)


if __name__ == "__main__":
    main()