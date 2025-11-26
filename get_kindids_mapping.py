# -*- coding: utf-8 -*-
"""
获取 kindids 对应的 equip_type_name 映射关系
"""
import requests
import json
import time

def get_kindids_mapping():
    """获取 kindids 到 equip_type_name 的映射"""
    
    # Cookie配置
    cookie_string = '__snaker__id=PLs0eyMC7lufxi8M; return_url=; login_id=d32f940f-c5c0-11f0-a6c5-7cd2d0ee40d7; _flow_group_v2=g27; fingerprint=oyaee5myhpl68wd5; area_id=1; last_login_roleid=00120251023212741_015902qbi6ly6b; last_login_role_serverid=159; recommend_typeids=1,2,3,4; recommend_url=https://xyq.cbg.163.com/cgi-bin/query.py?act=recommend_search&recommend_type=1; hb_MA-B480-7AA0C2ACD2CD_source=xyq.cbg.163.com; gdxidpyhxdE=fTS2ndKhN%2BM8BQSqM%2FokcOWiDXhA3mGYLtNh%2B%2FRa%2BgVzk10sj7pty%2FPIOsQqxu5OhuAxKKnG7rkte6Vxy9LJBoTEetjOEPBRXfSZqCD9HxYCzlyXzHh1iasUSOw1QEUYjyGB%2BbfIZqHe5%5CoG6xaYDWjQ787IMhU%2Fb0rl1UeyuTvACiJh%3A1763479970556; remind_offsale=1; _external_mark=direct; __session__=1; cbg_qrcode=v2.s.S8keh05Ivjdl69QFVbKQjV1WhayljDxOvmwrz80PD-TTRK7H; NTES_YD_SESS=rJh6b06apCXcV.nkApwkkelKhdRUSBv7PmEY6rdHz9KTxaw1xYbLveUn4qTja5RTzIA42Zzu0ckxELGqg4nXGdNkTMnlB.apG0MN8m24NgREq97psE.FG2BNLn2GCXOduutmfTel18bmsGDZYWix0MdG3d_9U.DdoKRb4ldNk6ptu4vDDBJN8ZIgY0yOfKCrOSSac3UOTrHnEn5NoAi52EyMwZa33bW1Kbvn9_TjsJFCS; NTES_YD_PASSPORT=h2RqyRk4pnqRDDMca2TJB9L3YuQXoLgfs.bmMyySQE1MgN.agb3pG9OHTf5kN7v5wJITlBwAr4S524e3LvfYhKakNtYJhqbaObT4YWkz6S_xKkFb7Gl6yLy.MpbaHCR2KJ3rrZVzQsa4AponWsfHEMU4yavK.foHfpvGXYsv5LhXicN_b6hLUOQPtUWu.MSdUJ7CoLG.Cq2A8BcRoby2tocIZ; S_INFO=1763609237|0|0&60##|15167832187; P_INFO=15167832187|1763609237|0|cbg|00&99|zhj&1763532265&cbg#zhj&330300#10#0#0|&0|null|15167832187; sid=v2.s.WfjjzZrIdYO3xBFx_KSWPSgVlz84rSqjeJkc8MmggMVl2hA6; trace_session_id=019A9F4D-64C2-FF29-07C4-3A5AE3B59B54; login_user_nickname=%25E6%2597%25A0%25E5%2590%258D%25E5%25B0%2591%25E4%25BE%25A0; is_user_login=1; login_user_icon=10; login_user_roleid=00120251023212741_015902qbi6ly6b; login_user_level=0; login_user_urs=yd.bbdbb39012684df9b@163.com; login_user_school=None; new_msg_num=2; unpaid_order_num=0; unpaid_order_price_total=0.00; wallet_data=%7B%22is_locked%22%3A%20false%2C%20%22checking_balance%22%3A%200%2C%20%22balance%22%3A%200%2C%20%22is_pay_freeze%22%3A%20%220%22%2C%20%22free_balance%22%3A%200%7D; last_login_serverid=159; alert_msg_flag=1'
    cookies = {}
    for cookie in cookie_string.split(';'):
        if '=' in cookie:
            key, value = cookie.strip().split('=', 1)
            cookies[key] = value
    
    kindids_array = [4,5,6,7,8,9,10,11,12,13,14,15,52,53,54,72,73,74,83]

    kindids_mapping = {}
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Referer': 'https://xyq.cbg.163.com/'
    }
    
    # 遍历每个 kindid，分别请求接口
    for kindid in kindids_array:
        timestamp = int(time.time() * 1000)
        url = (
            f"https://recommd.xyq.cbg.163.com/cgi-bin/recommend.py?"
            f"&_={timestamp}"
            f"&act=recommd_by_role"
            f"&page=1"
            f"&server_id=159"
            f"&areaid=1"
            f"&server_name=%E7%8F%8D%E5%AE%9D%E9%98%81"
            f"&kindid={kindid}"
            f"&view_loc=equip_list"
            f"&count=15"
        )
        
        response = requests.get(url, cookies=cookies, headers=headers, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            
            if data.get("status") == 1 and data.get("status_code") == "OK":
                equip_list = data.get("equip_list", [])
                
                # 从第一个项中获取 equip_type_name
                if equip_list and len(equip_list) > 0:
                    first_item = equip_list[0]
                    if 'equip_type_name' in first_item:
                        kindids_mapping[kindid] = first_item['equip_type_name']
        
        # 避免请求过快
        time.sleep(0.5)
    
    with open("kindids_mapping.json", 'w', encoding='utf-8') as f:
        json.dump(kindids_mapping, f, ensure_ascii=False, indent=2)
    
    return kindids_mapping


if __name__ == "__main__":
    get_kindids_mapping()
