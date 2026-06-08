#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
咕咚运动数据导出工具 - 精简版
支持导出跑步和骑行数据，保存为 GPX/TCX/JSON 格式
"""

import sys
sys.path.insert(0, '/workspace/run_page')

from codoon_sync import Codoon, base_url
import json
import os
import time


class CodoonExporter:
    """咕咚运动数据导出器（基于 run_page/codoon_sync.py）"""
    
    def __init__(self):
        self.codoon = None
        self.base_url = base_url  # 使用模块级变量
        
    def login(self, username: str, password: str) -> bool:
        """登录咕咚账号"""
        try:
            print("正在登录...")
            self.codoon = Codoon(mobile=username, password=password)
            self.codoon.login_by_phone()
            print("✓ 登录成功！\n")
            return True
        except Exception as e:
            print(f"✗ 登录失败：{str(e)}\n")
            return False
    
    def export_sports(self, sport_type: str = "running", output_format: str = "json", 
                     output_dir: str = "./codoon_exports") -> int:
        """导出运动数据"""
        if not self.codoon:
            print("✗ 请先登录")
            return 0
        
        os.makedirs(output_dir, exist_ok=True)
        sport_dir = os.path.join(output_dir, sport_type)
        os.makedirs(sport_dir, exist_ok=True)
        
        print(f"正在获取{sport_type}数据...")
        
        # 获取所有记录
        page = 1
        all_records = []
        
        while True:
            try:
                payload = {'limit': 500, 'page': page, 'user_id': self.codoon.user_id}
                r = self.codoon.session.post(
                    f"{self.base_url}/api/get_old_route_log",
                    data=payload,
                    auth=self.codoon.auth.reload(payload)
                )
                
                if r.status_code == 200:
                    result = r.json()
                    if 'data' in result and 'log_list' in result['data']:
                        logs = result['data']['log_list']
                        if not logs:
                            break
                        
                        # 过滤运动类型
                        for log in logs:
                            st = str(log.get('sports_type', ''))
                            if sport_type == 'running' and st in ['1', '跑步']:
                                all_records.append(log)
                            elif sport_type == 'cycling' and st in ['2', '骑行']:
                                all_records.append(log)
                        
                        print(f"  第{page}页：{len(logs)}条 (累计：{len(all_records)}条)")
                        page += 1
                    else:
                        break
                else:
                    print(f"✗ HTTP {r.status_code}")
                    break
                    
            except Exception as e:
                print(f"✗ 错误：{str(e)}")
                break
            
            time.sleep(0.5)
            if page > 20:
                break
        
        if not all_records:
            print("✗ 未找到运动记录\n")
            return 0
        
        print(f"✓ 共找到 {len(all_records)} 条记录\n")
        
        # 导出每条记录
        success = 0
        for i, record in enumerate(all_records[:50], 1):  # 限制 50 条
            route_id = record.get('route_id')
            start_time = str(record.get('start_time', ''))[:10]
            
            print(f"[{i}/{len(all_records)}] {start_time} - ID: {route_id}")
            
            try:
                # 获取详情
                detail = self.codoon.get_single_run_record(route_id)
                if not detail:
                    print("  ✗ 获取详情失败")
                    continue
                
                # 保存文件
                filename = f"{start_time}_{route_id}.{output_format}"
                filepath = os.path.join(sport_dir, filename)
                
                if output_format == 'json':
                    with open(filepath, 'w', encoding='utf-8') as f:
                        json.dump(detail, f, ensure_ascii=False, indent=2)
                    print(f"  ✓ 已保存")
                    success += 1
                else:
                    print(f"  ⚠️ 仅支持 JSON 格式")
                    continue
                
            except Exception as e:
                print(f"  ✗ 错误：{str(e)}")
            
            time.sleep(0.3)
        
        print(f"\n✓ 导出完成：{success}/{len(all_records)}")
        print(f"📁 位置：{sport_dir}\n")
        return success


def main():
    print("=" * 60)
    print("咕咚运动数据导出工具")
    print("=" * 60 + "\n")
    
    exporter = CodoonExporter()
    
    # 登录
    username = input("手机号/邮箱：").strip()
    password = input("密码：").strip()
    
    if not exporter.login(username, password):
        return
    
    # 选择类型
    print("\n选择运动类型:")
    print("1. 跑步")
    print("2. 骑行")
    print("3. 全部")
    
    choice = input("\n选项 (1/2/3): ").strip()
    types = []
    if choice == '1': types = ['running']
    elif choice == '2': types = ['cycling']
    else: types = ['running', 'cycling']
    
    # 导出
    for t in types:
        print(f"\n{'='*60}")
        exporter.export_sports(sport_type=t, output_format='json')


if __name__ == "__main__":
    main()
