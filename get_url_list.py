#!/usr/bin/env python
# coding: utf-8

# ### Q1 如果有些表格填的是无 那么有内容时的内容格式一定是string吗
# example: 审批结果的那些表头
# 
# ### Q2 如果现在是汉字 后面是否一定是汉字
# e.g. 匹配涉及到 [\u4e00-\u9fa9]

# In[1]:


from selenium import webdriver
import re

import time

from bs4 import BeautifulSoup

from util import *
from RightPage import Right

import json


import os

from GuidePage import Guide


path1 = 'sfdrive\geckodriver.exe'


region_code = '''440000 广东省
440300 深圳市'''

def run_spider(hurl,datapath):
    browser = webdriver.Firefox(executable_path = path1)
    browser.get(hurl)
    browser.implicitly_wait(30)
    # time.sleep(0.5)

    # browser_rt = webdriver.Firefox(executable_path = path1)
    # browser_gd = webdriver.Firefox(executable_path = path1)

    prefix = 'http://www.gdzwfw.gov.cn'

    text = browser.page_source 

    #### 关于 args 等信息 在py文件中修改

    # count = 0
    all_urls = []
    rt_idx = 0
    while True:
        level1_url_list = find_urls(text)  ## 拿到主页下的list
        all_urls.extend(level1_url_list)
        rt_idx += len(level1_url_list)

        flag = nextPage(browser,text)
        if flag == 0:
            break

        time.sleep(2)
        text = browser.page_source
        if rt_idx % 100 == 0:
            with open(datapath[:-1]+'.json','w+') as f:
                json.dump(all_urls,f,ensure_ascii=False,indent=4)

        
    with open(datapath[:-1]+'.json','w+') as f:
        json.dump(all_urls,f,ensure_ascii=False,indent=4)
    browser.close()
    # browser_rt.close()
    # browser_gd.close()



region = region_code.split('\n')
# print(len(region))



for reg in region:
# for reg in sz:
    reg = reg.split(' ')
    datapath = reg[1]+'/'
    if not os.path.exists(datapath):
        os.makedirs(datapath)
    hurl = 'http://www.gdzwfw.gov.cn/portal/affairs-public-duty-list?region={}&deptCode='.format(reg[0])
    run_spider(hurl,datapath)

