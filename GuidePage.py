from selenium import webdriver
import re
import time
from bs4 import BeautifulSoup
from util import *
from RightPage import Right
import json

class BasicPage:   #填充内容
    '''  基类 用于disp/fill函数处理'''
    def __init__(self):
#         self.f = fout
        self.content = {}
    
    def fill_content(self,tc1,tc2):
        assert len(tc1) == len(tc2)
        for k,v in zip(tc1,tc2):
            if len(v) == 0:
                continue
            else:
                self.content[k] = v
    
    def disp(self,fout):
        tmp = json.dumps(self.content,ensure_ascii=False,indent = 4)
        fout.write(tmp+'\n')

class BasicInfo(BasicPage):
    def __init__(self,text):
        super().__init__()
        self.binfo = {} ### 基础信息
        self.kuayv = {} ###跨域通办
        self.xinxi = {} ### 审批信息
        self.jieguo = {} ### 审批结果
        self.chengxv = {} ### 特别程序
        # self.fanwei = {}###受理范围
        # self.tiaojian = {}###
        # self.wangshang ={}
        # self.xianxia ={}
        # self.cailiao ={}
        # self.shoufei ={}
        # self.sheding = {}
        # self.falv = {}
        # pat = '<h2 id="matters-part1".*?>基本信息</h2>(.*?)收起'
        # pat = '<div class="guide-basic-info">([\w\W]*)</td></tr></tbody></table></div> <!----></div> <!----> <!----> <div data-v-5efdb8b4=""'#2021.11.16注释，解析有错，结尾表格错误
        pat1 = '<div class="guide-basic-info">([\w\W]*) <!----> <!----> <div data-v-5efdb8b4=""'
        pat2 = '<div class="guide-basic-info">([\w\W]*)</tbody></table></div> <!----> <div data-v-5efdb8b4=""'
        s1 = re.search(pat1,text,re.S)
        s2 = re.search(pat2,text,re.S)

        if s1 == None and s2 == None:
            self.text = None
        elif s1 != None:
            s1 = s1.groups()[0]
            self.text = s1
        else:
            s2 = s2.groups()[0]
            self.text = s2
    def get_binfo(self):  #OK 
        '''
        获得页面 起始表格 的信息
        '''
        text = self.text
        pat1 = '<h2 id="jcxx" class="matters-subtitle">基础信息</h2>([\w\W]*)<h2 id="kytb" class="matters-subtitle">跨域通办</h2>'
        pat2 = '<h2 id="jcxx" class="matters-subtitle">基础信息</h2>([\w\W]*)</tr></tbody></table></div> <!----> <h2 id="'
        info_part1 = re.search(pat1,text,re.S)   ### 得到基本信息部分的网页源代码，然后在源代码中找到相应数据
        info_part2 = re.search(pat2,text,re.S)
        if info_part1 == None and info_part2 == None:
            print('Info Part None ')
            return
        if info_part1 != None:
            info_part = info_part1.groups()[0] 
        else :
            info_part = info_part2.groups()[0] 
#         print(info_part)
        
#         pat1 = r'<th>(.*?)</th>.*?<td.*?><p class="matters-truncate">(.*?)</p>'
        pat1 = r'<th>(.*?)</th>.*?<td.*?>(.*?)</td>'
        tb = re.findall(pat1,info_part,re.S)  ### 得到具体信息

        for item in tb:
            k,v = item
            if k == '法定办结时限' or k == '承诺办结时限' or k== '实施编码' or k == '业务办理项编码' or k == '基本编码':
                btm = BeautifulSoup(self.text)
                
                # print('******************')
                v = replace_brac(v)
                v = v.replace('\n','').replace(' ','').replace('\t','').replace('&nbsp;','')
                # if v.split('(')  
                # v = handle_time(v,btm)

            if type(v) == str:
                v = replace_brac(v)
                v = replace_text(v)
            self.binfo[k] = v
    def get_kuayv(self):
        ''' 获得跨域通办'''
        text = self.text
        # pat1 = '<h2 id="jcxx" class="matters-subtitle">基础信息</h2>([\w\W]*)<h2 id="kytb" class="matters-subtitle">跨域通办</h2>'
        # pat2 = '<h2 id="jcxx" class="matters-subtitle">基础信息</h2>([\w\W]*)</td></tr></tbody></table></div> <!----> <h2 id="'
        # info_part1 = re.search(pat1,text,re.S)   ### 得到基本信息部分的网页源代码，然后在源代码中找到相应数据
        # info_part2 = re.search(pat2,text,re.S)
        # if info_part1 == None and info_part2 == None:
        #     print('Info Part None ')
        #     return
        pat = '<h2 id="kytb" class="matters-subtitle">跨域通办</h2>([\w\W]*)<h2 id="spxx" class="matters-subtitle">审批信息</h2>'
#         pat = r'<table class="matters-table matters-table-material matters-table-info".*?>(.*?)</table>'
        raw_html = re.search(pat,text,re.S) ## 获得跨域通办部分的源代码
        if raw_html == None:
            print('Result None ')
            return
        raw_html = raw_html.groups()[0]
        
        pat1 = r'<th><div style="min-width:.*?">(.*?)</div></th>'
        head = re.findall(pat1,raw_html,re.S)
        
        pat2 = r'<td>(.*?)</td>'
        body = re.findall(pat2,raw_html,re.S)
        
        for k,v in zip(head,body):
            v = replace_text(v)
            v = replace_brac(v)
            self.kuayv[k] = v

    def get_approval(self):
        ''' 获得审批信息 '''
        text = self.text
        pat = '<h2 id="spxx" class="matters-subtitle">审批信息</h2>([\w\W]*)</td></tr></tbody></table></div> <h2 id="spjg" class="matters-subtitle">审批结果</h2>'
        raw_html = re.search(pat,text,re.S) ## 获得审批结果部分的源代码
        if raw_html == None:
#             print('Approval None ')
            return
        raw_html = raw_html.groups()[0]
#         print(raw_html)
        pat1 = r'<th>(.*?)</th>.*?<td>(.*?)</td>'
        tb = re.findall(pat1,raw_html,re.S)
        for k,v in tb:
            v = replace_text(v)
            v = replace_brac(v)
            self.xinxi[k] = v.replace('\n','').replace('\t','')

    def get_result(self):
        ''' 获得审批结果'''
        text = self.text
        pat1 = '<h2 id="spjg" class="matters-subtitle">审批结果</h2>([\w\W]*)</table></div> <!----></div>'
        pat2 = '<h2 id="spjg" class="matters-subtitle">审批结果</h2>([\w\W]*)<h2 id="tbcx" class="matters-subtitle">特别程序</h2>'
#         pat = r'<table class="matters-table matters-table-material matters-table-info".*?>(.*?)</table>'
        raw_html1 = re.search(pat1,text,re.S) ## 获得审批结果部分的源代码
        raw_html2 = re.search(pat2,text,re.S) ## 获得审批结果部分的源代码        
        if raw_html1 == None and raw_html1 == None:
            print('审批结果 None ')
            
            return
        
        elif raw_html1 != None and raw_html2 != None:
            if raw_html1.span()[1]>raw_html2.span()[1]:
                raw = raw_html2.groups()[0]
        else:
            raw = raw_html1.groups()[0]
        
        pat1 = r'<th><div style="min-width:.*?">(.*?)</div></th>'
        head = re.findall(pat1,raw,re.S)
        
        pat2 = r'<td>(.*?)</td>'
        body = re.findall(pat2,raw,re.S)
        
        for k,v in zip(head,body):
            v = replace_text(v)
            v = replace_brac(v)
            self.jieguo[k] = v
            

    
#     def get_code(self):
#         '''获得编码代码'''
#         text = self.text
#         pat = r'<h3>编码代码</h3>.*?<table.*?>(.*?)</table>'
#         raw_html = re.search(pat,text,re.S)  ## 获得编码代码的网页源码
# #         print(raw_html)
#         if raw_html == None:
#             print('Code None')
#             return
#         raw_html = raw_html.groups()[0]
# #         print(raw_html)
#         pat1 = r'<th>(.*?)</th>.*?<td>(.*?)</td>'
#         tb = re.findall(pat1,raw_html,re.S)
#         for k,v in tb:
#             v = re.sub(r'<.*?>', "", v)  ### 去除实施主体编码的头尾源码<p .*?></p>
#             self.code[k] = v.replace('\n','').replace('\t','')
            
    def get_special_pro(self):
        ''' 处理特殊程序这个表格 '''
        text = self.text
        # pat = '<h2 id="tbcx" class="matters-subtitle">特别程序</h2>([\w\W]*)</td>'
        pat = '<h2 id="tbcx" class="matters-subtitle">特别程序</h2>([\w\W]*)</tr>'
        raw_html = re.search(pat,text,re.S)  ## 获得编码代码的网页源码
        # print('***********************')
        # print(raw_html)
        if raw_html == None:
            print('Procedure None')
            return
        raw_html = raw_html.groups()[0]
#         print(raw_html)
        
        pat1 = '<th>.*?([\u4e00-\u9fa9]+).*?</th>'
        th = re.findall(pat1,raw_html,re.S)
        
        pat1 = '<td>(.*?)</td>'
        td = re.findall(pat1,raw_html,re.S)
        
        for k,v in zip(th,td):
            v = replace_brac(v)
            v = replace_text(v)
            self.chengxv[k] = v
        
#     def get_others(self):
#         ''' 处理其他信息这个表格'''
#         text = self.text
#         pat = r'<h3>其他信息</h3>.*?<table.*?>(.*?)</table>'
#         raw_html = re.search(pat,text,re.S)  ## 获得编码代码的网页源码
#         if raw_html == None:
#             print('Procedure None')
#             return
#         raw_html = raw_html.groups()[0]
# #         print(raw_html)
#         pat1 = '<th>.*?([\u4e00-\u9fa9]+).*?</th>'
#         th = re.findall(pat1,raw_html,re.S)
        
#         pat1 = '<td>(.*?)</td>'
#         td = re.findall(pat1,raw_html,re.S)
        
#         for k,v in zip(th,td):
#             v = replace_brac(v)
#             v = replace_text(v)
#             self.others[k] = v
            
    def handle_infos(self):     #获取信息
        self.get_binfo() #O
        self.get_kuayv() #O
        self.get_approval()
        self.get_result()
        self.get_special_pro()
        # self.get_intermediary()
        # self.get_others()
        # self.get_code()
        # tc1 = ['基础信息']  #OK
        # tc2 = [self.binfo]

        tc1 = ['基础信息','跨域通办','审批信息','审批结果','特殊程序']  #OK
        tc2 = [self.binfo,self.kuayv,self.xinxi,self.jieguo,self.chengxv]
        #         
        # tc1 = ['基础信息','跨域通办','审批信息','审批结果','受理范围','受理条件','网上办理流程','线下办理流程','材料清单','收费项目信息','设定依据','法律救济']
        # tc2 = [self.binfo,self.approval,self.result,self.code,self.special_pro,self.intermedia,self.others]
        self.fill_content(tc1,tc2)
class BasicAccept(BasicPage):

    ''' 处理受理标准 '''
    def __init__(self,text):
        super().__init__()
        self.scope = {}  ## 受理范围
        self.condition = {} ## 受理条件
        
        pat1 = r'<h2 id="slfw" class="matters-subtitle">受理范围</h2>(.*?)</tbody>'
        
        self.text1 = S_search(pat1,text)
        
        pat2 = r'<h2 id="sltj" class="matters-subtitle">受理条件</h2>([\w\W]*)</div></div> <div id="matters-process"'
        self.text2 = S_search(pat2,text)
        
        
    def get_condition(self):
        pat = '<p.*?>(.*?)</p>'
        tmp = S_search(pat,self.text2)
        self.condition['受理条件'] = tmp
        
    def get_scope(self):
        pat1 = r'<th.*?>(.*?)</th>.*?<td.*?>(.*?)</td>'
        tb = re.findall(pat1,self.text1,re.S)
        for k,v in tb:
            v = replace_text(v)
            v = replace_brac(v)
            self.scope[k] = v
            
    def handle_acc(self):
        
        if self.text1 == '':
            return
        
        self.get_condition()
        self.get_scope()
        
        tc1 = ['受理范围','受理条件']
        tc2 = [self.scope,self.condition]
        self.fill_content(tc1,tc2)

# def handle_evi(v,btm):
#     '''
#     input: 材料中的详细依据
#     out: 格式化后的信息  [ 法规明晨，文号，内容等 ]
#     '''
#     res = []
#     text1 = v
#     if 'javascrip' in text1 and 'data-target' in text1:
#         patj = 'data-target="(.*?)"'
#         idsx = S_search(patj,text1)
#         if idsx == "":
#             return ""
#         else:
            
#             idsx = idsx.replace('#','')
#             text2 = btm.find_all(id = idsx)
            
#             if len(text2) != 0:
#                 text2 = str(text2[0])
#             else:
#                 text2 = ''
# #             print(text2)
#             patbd = r'<table.*?>(.*?)</table>'
# #             patbd = '<div class="modal-bd">.*?<p>(.*?)</p>' ###############################################################毁在这个<p></p>
#             text3 = S_search(patbd,text2)
            
#             ths = re.findall('<th>(.*?)</th>',text3,re.S)
#             tds = re.findall('<td>(.*?)</td>',text3,re.S)
            
#             edict = {}
#             for k,v in zip(ths,tds):
#                 k = replace_brac(k)
#                 k = replace_text(k)
#                 v = replace_brac(v)
#                 v = replace_text(v)
#                 edict[k] = v
# #             print(edict)
#             return str(edict)
                
#     else:
#         return ''
           
    
# def handle_req(v,btm):
#     '''
#     input: 材料中的其他要求
#     out: 格式化后的信息  [ 法规明晨，文号，内容等 ]
#     '''
#     res = {}
#     text1 = v
#     if 'javascrip' in text1 and 'data-target' in text1:
#         patj = 'data-target="(.*?)"'
#         idsx = S_search(patj,text1)
#         if idsx == "":
#             return ""
#         else:
            
#             idsx = idsx.replace('#','')
#             text2 = btm.find_all(id = idsx)
            
#             if len(text2) != 0:
#                 text2 = str(text2[0])
#             else:
#                 text2 = ''
# #             print(text2)
# #             patbd = r'<table.*?>(.*?)</table>'
#             patbd = '<div class="modal-bd">.*?<p>(.*?)</p>' 
#             text3 = S_search(patbd,text2)
#             text3 = text3.replace('\n','').replace('\t','')
#             tlst = text3.split('<br/>')
#             if len(tlst) == 1:
#                 return text3
#             else:
#                 for tt in tlst[:-1]:
#                     tt = tt.split('：')
#                     if len(tt) < 2:
#                         res['其他'] = tt[0]
#                     else:
# #                     print(tt)
#                         res[tt[0]]= tt[1]
                    
#             return str(res)
                
#     else:
#         return ''

# def handle_source(v,btm):
#     '''
#     input: 材料中的填报须知与来源
#     out: 格式化后的信息  [ 法规明晨，文号，内容等 ]
#     '''
#     res = ''
#     text1 = v
#     if 'javascrip' in text1 and 'data-target' in text1:
#         patj = 'data-target="(.*?)".*?填报须知'
#         idsx = S_search(patj,text1)
#         if idsx == "":
#             return ""
#         else:
            
#             idsx = idsx.replace('#','')
#             text2 = btm.find_all(id = idsx)
            
#             if len(text2) != 0:
#                 text2 = str(text2[0])
#             else:
#                 text2 = ''
# #             print(text2)
# #             patbd = r'<table.*?>(.*?)</table>'
#             patbd = '<div class="modal-bd">.*?<p>(.*?)</p>' 
#             text3 = S_search(patbd,text2)
#             text3 = text3.replace('\n','').replace('\t','')
#             res = '填报须知'+'('+text3+')'
# #             print(res)
            
#         patj = 'data-target="(.*?)".*?来源渠道'
#         tmp = re.search(patj,text1)
#         if tmp == None:
#             idsx = ''
#         else:
#             idsx = tmp.groups()[0]
# #         idsx = S_search(patj,text1)
#         if idsx == "":
#             return ""
#         else:
            
#             idsx = idsx.replace('#','')
#             text2 = btm.find_all(id = idsx)
            
#             if len(text2) != 0:
#                 text2 = str(text2[0])
#             else:
#                 text2 = ''
# #             print(text2)
# #             patbd = r'<table.*?>(.*?)</table>'
#             patbd = '<div class="modal-bd">(.*?)</div>' 
#             text3 = S_search(patbd,text2)
#             text3 = text3.replace('\n','').replace('\t','')
#             s2 = re.findall('<p>(.*?)</p>',text3,re.S)
#             tdict = {}
#             for s1 in s2:
#                 s1 = s1.split('：')
#                 tdict[s1[0]] = s1[1]
        
#             if res == "":
#                 cflag = ''
#             else:
#                 cflag = ','
            
            
#             res = res + cflag + '来源渠道'+'('+str(tdict)+')'
#             return res
                
#     else:
#         return ''
    

### 前面均为本类所需要的函数
# class Materials(BasicPage):
    
#     def __init__(self,text):
#         super().__init__()
#         soup = BeautifulSoup(text,'lxml')#选择lxml作为解析器
#         tb1 = soup.find_all(id = 'matters-cond')
#         if len(tb1) == 0:
#             tb1 = ''
#         else:
#             tb1 = str(tb1[0])
#         self.soup = soup
#         pat1 = '<thead>(.*?)</thead>'
#         self.thead = S_search(pat1,tb1)
#         pat2 = '<tbody.*?>(.*?)</tbody>'
#         self.tbody = S_search(pat2,tb1)
        
#         self.appli = []
        
#     def handle_td(self,text):
#         ''' 处理材料表格 '''
# #         print(text)
# #         print('*****')
#         if '查看材料依据' in text:  ## 处理材料依据
#             evi = handle_evi(text,self.soup)
#         else:
#             evi = ''
# #         print(evi+'*********')
# #             return evi
#         if '其他要求' in text:
#             req  = handle_req(text,self.soup)
#         else:
#             req = ''
            
#         if '来源渠道' in text or '填报须知' in text:
#             source = handle_source(text,self.soup)
#             return source
        
#         ''' 整理表格内容，融合url '''
#         if "FILEPATH" not in text:        
#             t = replace_brac(text)
#             t = replace_text(t)
#             t = t.replace('<br>',',').replace('<br/>',',')
#             if req == '' and evi == '':
#                 return t
#             elif req != '':
#                 return t+'('+req+')'
#             elif evi != '':
#                 return t+'('+evi+')'
            
#         else:
#             tstr = ''
#             tlst = re.findall('<a.*?"FILEPATH":"(.*?)".*?>(.*?)<.*?</a>',text,re.S)
#             for t in tlst:
#                 a,b = t
#                 a = 'http:'+a
#                 if tstr == '':
#                     fstr = ''
#                 else:
#                     fstr = ','
#                 tstr = tstr + fstr + b + '('+ a + ')'
#             return tstr
        
#     def get_appli(self):
#         hpat = '<th>.*?<div.*?>(.*?)</div>.*?</th>'
#         head = re.findall(hpat,self.thead,re.S)  ## 表头
        
#         hpat = '<td.*?>(.*?)</td>'
#         body1 = re.findall(hpat,self.tbody,re.S)
#         body = []
# #         print(body1)
        
#         i = 0
#         for b in body1:
            
# #             b1 = replace_text(b)
#             b1 = self.handle_td(b)
#             body.append(b1)
#             i += 1
        
#         dt = {}
#         for i in range(len(body)):
#             dt[head[i%6]] = body[i]
#             if i%6 == 5:
#                 self.appli.append(dt)
#                 dt = {}
                
#     def handle_appli(self):
#         if self.thead == '':
#             return
#         self.get_appli()
        
#         tc1 = ['申请材料']
#         tc2 = [self.appli]
#         self.fill_content(tc1,tc2)


# class BasicFee(BasicPage):
    
#     def __init__(self,text):
#         super().__init__()
#         pat = '<h2 id="matters-part7" class="matters-subtitle">收费项目信息</h2>(.*?)</table>'
#         self.text = S_search(pat,text)
        
#         self.fee = []
# #         self.text = replace_text(self.text)
# #         self.text = replace_brac(self.text)
    
#     def get_fee(self):
#         thead = re.findall('<th>(.*?)</th>',self.text,re.S)
#         tbody = re.findall('<td>(.*?)</td>',self.text,re.S)
        
#         tbody = Expand(thead,tbody)   ### return [[],[],[]]
# #         print(thead)
# #         print(tbody)
#         for tb in tbody:
#             fee = {}
#             for k,v in zip(thead,tb):
#                 k = replace_brac(k)
#                 k = replace_text(k)

#                 v = replace_brac(v)
#                 v = replace_text(v)

#     #             print(k,v)

#                 fee[k] = v
#             self.fee.append(fee)
            
    
#     def handle_fee(self):
#         if self.text == '' or '收费项目名称' not in self.text:
# #             print('无收费项目')
#             return 
#         self.get_fee()
#         tc1 = ['收费项目']
#         tc2 = [self.fee]
#         self.fill_content(tc1,tc2)

# class BasicRem(BasicPage):  #法律救济
    
#     def __init__(self,text):
#         super().__init__()
#         self.review = {}  ### 行政复议
#         self.sue = {}     ### 行政诉讼
        
#         pat = '<h2.*?>法律救济</h2>(.*?)id="matters-scrollspy"'
#         s1 = re.search(pat,text,re.S)
#         if s1 == None:
#             self.text = None
#         else:
#             s1 = s1.groups()[0]
#             self.text = s1
        
#         pat1 = r'<div class="gd-col gd-col-6">(.*?)</div>'
#         self.ab = re.findall(pat1,self.text,re.S)
    
#     def get_inp(self,text):
#         ''' 获得<p>...</p>中的内容 '''
#         pat = '<p>(.*?)</p>'
#         tb = re.search(pat,text,re.S)
#         if tb == None:
#             return ""
#         else:
#             tb = tb.groups()[0]
#             return replace_text(tb)
        
#     def get_review(self):
#         ''' 获得行政复议的内容'''
#         a = self.get_inp(self.ab[0])
#         a = a.split('<br>')
#         a1 = [ta.split('：') for ta in a]
#         for ta1 in a1:
#             self.review[ta1[0]] = ta1[1]
            
#     def get_sue(self):
#         b = self.get_inp(self.ab[1])
#         b = b.split('<br>')
#         b1 = [tb.split('：') for tb in b]
#         for tb1 in b1:
#             self.sue[tb1[0]] = tb1[1]
            
#     def handle_rem(self):
#         self.get_review()
#         self.get_sue()
        
#         tc1 = ['行政复议','行政诉讼']
#         tc2 = [self.review,self.sue]
#         self.fill_content(tc1,tc2)


class BasicDeal(BasicPage):
    ''' 处理办理流程 '''
    def __init__(self,text):
        super().__init__()
        self.online = {}
        self.outline = {}
        soup = BeautifulSoup(text,'lxml')#选择lxml作为解析器
        tb = soup.find_all(id ="matters-process")
        # with open('流程1.txt','w+',encoding='utf-8') as f:
        #     f.write(str(tb[0]),str(tb[1]))
        # print(str(tb[0]))
        # print(str(tb[1]))
        # if len(tb[0]) == 0:
        # tb1 = soup.find_all(class_ = "matters-truncate")
        # self.text1 = str(tb1[0])
        
        # tb2 = soup.find_all(id='tab2')
        # if len(tb2) == 0:
        #     tb2 = soup.find_all(id='li_tab2')
        self.text = str(tb[0])
        

        
    def get_filepath(self,text):
        # print(text)
        pat = '"FILEPATH":"(.*?)"'
        url = re.findall(pat,text,re.S)
        if len(url) == 0:
            pat = 'FILEPATH&quot;:&quot;(.*?)&quot'
            url = re.findall(pat,text,re.S)
        print(url)
        return url[0]
    
    def get_inp(self,text):   #获得步骤名
        ''' 获得<p>...</p>中的内容 '''     
        pat = '<p.*?>(.*?)</p>'
        tb = re.search(pat,text,re.S)
        if tb == None:
            return ""
        else:
            tb = tb.groups()[0]
            return replace_text(tb)
    
    def fillc(self,order):
        '''
        BeautifulSoup后的防止报错操作
        '''
        if len(order) >= 0:
            order = str(order[0])
            order = replace_brac(order)
        else:
            order = ''
        return order
    
    def get_pro_content(self,text):
        res = []
        soup = BeautifulSoup(text,'lxml')
        items = soup.find_all(class_ = 'matters-process-item')
        for item in items:
            rd = {}
            
            order = item.find_all(class_="matters-process-item-order")
            order = self.fillc(order)
            rd['序号'] = order
            
            header = item.find_all(class_ = 'matters-process-item-header')
            if len(header) == 0:
                header = ''
            else:
                header = str(header[0])
            
            ## 收件等跟在序号后面的文字
            act = S_search('<p>(.*?)</p>',header)
            rd['环节'] = act
            
            tp = re.findall('<li>(.*?)</li>',header,re.S) # time,person
#             print(tp)
            ### 直接认为有该信息
            time = tp[0]
            time = time.split('：')
            rd[time[0]] = time[1]
            
            person = tp[1]
            person = person.split('：')
            rd[person[0]] = person[1]
            

            st = item.find_all(class_="matters-process-item-text")
            if len(st) >= 0:
                st = str(st[0])
                st = replace_brac(st)
            else:
                st = ''
            tips = item.find_all(class_="matters-process-item-tips")
#             st = item.find_all(class_="matters-process-item-text")
            if len(tips) >= 0:
                tips = str(tips[0])
                tips = replace_brac(tips)
            else:
                tips= ''
            rd['标准'] = st+'\n'+tips
            res.append(rd)
        return res
#             print(type(item))
        
#         print(items[0])
        
    def get_step(self):
        '''获得步骤信息（线上线下相同）'''
        # <h2 class="matters-subtitle" style="height: 0px; visibility: hidden; margin: 0px;">\n              办理流程\n            </h2>
        # title = S_search('<h2 class="matters-subtitle" style="height: 0px; visibility: hidden; margin: 0px;">(.*?)</h2>',self.text)
        title = S_search('<h2 class="mb-24">(.*?)</h2>',self.text)
        if title != '':
#             print(title)
            res = self.get_pro_content(self.text)
#             print(res)
            self.content[title] = res
        else:  ## 获得一行字
            list1 = self.text.split('<h2>线下办理流程</h2>')
            if list1[0] != None:
                pstr = self.get_inp(list1[0])
                if pstr == "":
                    pass
                else:
        #             print(pstr)
                    if '<br>' in pstr:
                        p = pstr.split('<br>',1)
                    elif '<br/>' in pstr:
                        p = pstr.split('<br/>',1)
                    else:
                        p =  ['办理流程说明',pstr]

                    self.online[p[0]] = replace_brac(p[1])
                    
            if list1[1]!= None:
                pstr = self.get_inp(list1[1])
                if pstr == "":
                    return
                else:
        #             print(pstr)
                    if '<br>' in pstr:
                        p = pstr.split('<br>',1)
                    elif '<br/>' in pstr:
                        p = pstr.split('<br/>',1)
                    else:
                        p =  ['办理流程说明',pstr]

                    self.outline[p[0]] = replace_brac(p[1])
                    return                
    def get_online(self):
        ''' 得到线上信息'''
             
        if re.search('FILEPATH',self.text) == None:
            url = 'None'
        else:
#             print()
            url = self.get_filepath(self.text)
            url = 'http:'+url
        self.online['线上办理流程说明'] = url   ### 流程图url
        
    def get_outline(self):
        ''' 得到线下的流程图url '''
        
        if re.search('FILEPATH',self.text) == None:
            url = 'None'
        else:
            url = self.get_filepath(self.text)
            url = 'http:'+url
        self.outline['线下办理流程说明'] = url
        
        
        
    def handle_deal(self):
        self.get_step()
        self.get_online()
        self.get_outline()
        
        tc1 = ['网上办理流程','线下办理流程']
        tc2 = [self.online,self.outline]
        self.fill_content(tc1,tc2)
        

# class BasicSp(BasicPage):
    
#     def __init__(self,text):
#         super().__init__()
#         self.setting = []
#         self.implement = {}
#         soup = BeautifulSoup(text,'lxml')#选择lxml作为解析器
        
#         tb3 = soup.find_all(id='tab3')
#         if len(tb3) == 0:
#             tb3 = soup.find_all(id='li_tab3')
#         self.text1 = str(tb3[0])
        
#         tb4 = soup.find_all(id='tab4')
#         if len(tb4) == 0:
#             tb4 = soup.find_all(id='li_tab4')
#         self.text2 = str(tb4[0])
#     def get_tr(self,text):
#         pat = '<tr.*?>.*?<th width.*?>(.*?)</th>.*?<td>(.*?)</td>.*?</tr>'
#         tr = re.findall(pat,text,re.S)
#         return tr
#     def get_setting(self):
#         trs = self.get_tr(self.text1)
# #         print(trs)
#         trs_len = len(trs)
#         i = 0
#         while(i<trs_len):
#             tr_dict = {}
#             for j in range(6):
#                 a = trs[i][0]
#                 b = trs[i][1]
# #                 print(a,b)
#                 b = replace_brac(b)
#                 i += 1
#                 tr_dict[a] = b
            
#             self.setting.append(tr_dict)
#     def get_implement(self):
#         trs = self.get_tr(self.text2)
#         if len(trs) == 0:
#             return
#         for a,b in trs:
#             b = replace_brac(b)
#             self.implement[a] = b   
#     def handle_sp(self):
#         self.get_setting()
#         self.get_implement()
        
#         tc1 = ['设定依据','实施依据']
#         tc2 = [self.setting,self.implement]
        
#         self.fill_content(tc1,tc2)

class Guide(BasicPage):
    def __init__(self,browser,text,url,idx,pid):
        super().__init__()
        self.content['url'] = url
        self.content['last_level_id'] = idx
        self.content['pid'] = pid
        # print(text)
        # self.infos = BasicInfo(text)  ### 基本信息
        # self.accept = BasicAccept(text) ### 受理标准*
        self.procedure = BasicDeal(text) ### 办理流程
        # self.meter = Materials(text) ### 申请材料*
        # self. = Basickuayv(text) ### 
        # self.xinxi = Basicxinxi(text) ##
        # self.jieguo = Basicjieguo(text) ### 
        # self.fanwei = Basicfanwei(text)   ## 
        # self.tiaojian = Basictiaojian(text)     ## 
        # self.wangshang = Basicwangshang(text) ##
        # self.xianxia = Basicxianxia(text) ### 
        # self.cailiao = Basiccailiao(text) ##
        # self.shoufei = Basicshoufei(text) ### 
        # self.sheding = Basicsheding(text)   ## 
        # self.falv = Basicfalv(text)     ## 
    def get_infos(self):
        ''' 利用上面的类生成基本信息'''  #基本信息：包括跨域
        self.infos.handle_infos()

    def get_shouli(self):
        self.accept.handle_acc()   
    def get_liucheng(self):
        self.procedure.handle_deal()   
    # def get_tiaojian(self):
    #     self.procedure.handle_deal()
    # def get_wangshang(self):
    #     self.procedure.handle_deal()    
    # def get_xianxia(self):
    #     self.procedure.handle_deal()
    # def get_cailiao(self):
    #     self.procedure.handle_deal()  
    # def get_shoufei(self):
    #     self.procedure.handle_deal()
    # def get_sheding(self):
    #     self.procedure.handle_deal()    
    # def get_falv(self):
    #     self.procedure.handle_deal()
    def handle_guide(self):
        # self.get_infos()  #基本信息类
        # self.get_shouli()   #受理标准
        self.get_liucheng()  #办理流程
        # self.get_xinxi()
        # self.get_jieguo()
        # self.get_fanwei()
        # self.get_tiaojian()
        # self.get_wangshang()
        # self.get_xianxia()
        # self.get_cailiao()
        # self.get_shoufei()
        # self.get_sheding()
        # self.get_falv() 

        # tc1 = ['基础信息','跨域通办','审批信息','审批结果','受理范围',
                # '受理条件','网上办理流程','线下办理流程','材料清单','收费项目信息','设定依据','法律救济']
        # tc1 = ['基本信息','受理标准','办理流程']
        # tc2 = [self.infos.content,self.accept.content,self.procedure.content]

        tc1 = ['办理流程']
        tc2 = [self.procedure.content]

        self.fill_content(tc1,tc2)