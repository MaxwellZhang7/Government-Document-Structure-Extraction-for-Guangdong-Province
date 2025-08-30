#!/usr/bin/env python
# coding: utf-8

# In[ ]:


# '''
# ## 定义权责清单类（即第一级别的子页面）
# 具体类的属性在本代码最后给出
# '''


# In[ ]:


from selenium import webdriver
import re
import time
import json

from util import nextPage
from util import S_search
from util import TimeoutException


# In[ ]:



class Right:
    
    def __init__(self,url,idx):
        self.page = {}
        self.page['idx'] = idx
        self.page['url'] = url
    
    def get_info(self,text):
        ''' 获得基本信息'''
        pat1 = '<h1 class=.*?id="item-name-title" title=(.*?)>(.*?)</h1>'
        self.page['事项名称'] = S_search(pat1,text)
        pat = '<label>(.*?)</label>.*?<div class="desc-content".*?>(.*?)</div>'
        infos = re.findall(pat,text,re.S)
        for info in infos:
            self.page[info[0]] = info[1]
        
    def get_urls(self,browser):
        '''获得办事指南页面的urls'''
        pat = '<a title=".*?" href="(.*?)" target="_blank">'
        urls = []
        while True:
            time.sleep(2)
            text = browser.page_source
            tbody = re.search(r'<tbody>(.*?)</tbody>',text,re.S)
            if tbody == None:
                break
            else:
                tbody = tbody.groups()[0]
            turls = re.findall(pat,tbody,re.S)
            
            for st_url in turls:
                if st_url not in urls and (not st_url.startswith('http')):
                    urls.append(st_url)  ## 解决在线申办 以及 申请材料 这两个链接的问题
            
#             urls.extend(turls[::2])  
#             ''' ***在线申办*** 无效的情况下，表格每一行仅有 ***真正的url*** 和 ****申请材料*** 这两个链接重复
#             因此通过上述手段 去重'''
            flag = nextPage(browser,text)
#             print(flag)
            if flag == 0:
#                 print('break')
                break
        s_urls = []
        for turl in urls:
            turl = turl.replace('#matters-part4','')
            if turl not in s_urls:
                s_urls.append(turl)
        self.page['checklist_urls'] = s_urls
        
    def handle_page(self,browser):
        text = browser.page_source
        self.get_info(text)
        self.get_urls(browser)


# In[ ]:


# test
# if __name__ == '__main__':

    # path1 = 'sfdrive\geckodriver.exe'
    # datapath = '深圳市/'
    # browser_rt = webdriver.Firefox(executable_path = path1)
    # with open('深圳市.json','r') as f:
    #     level1_url_list = json.load(f)
    # length = len(level1_url_list)
    # prefix = 'http://www.gdzwfw.gov.cn'
    # rt_idx = 0
    # for lev_url in level1_url_list:
        
    #     lev_url = lev_url.replace('amp;','')
    #     url = prefix + lev_url
    #     if rt_idx <= 470:
    #         rt_idx += 1
    #         continue
    #     try:
    #         browser_rt.get(url)
    #         browser_rt.implicitly_wait(30) 
    #     except Exception as e:
    #         print(e.args)
    #         # print('TimeoutException: '+lev_url)

    #     right = Right(url,rt_idx)
    #     right.handle_page(browser_rt)
        
    #     with open(datapath+str(rt_idx)+'.json','w+',encoding='utf-8') as fout:
    #         json.dump(dict(right.page.items()),fout,ensure_ascii=False,indent = 4)
    #     rt_idx += 1
    #     print(str(rt_idx)+'/'+str(length))