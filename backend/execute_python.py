# pip install jupyter_client
# pip install ipykernel
from jupyter_client.manager import start_new_kernel
import logging

logger = logging.getLogger(f'2brain.{__name__}')


def run_code(code, client):
    """执行代码并获取输出结果"""
    try:
        # 发送代码执行请求
        client.execute(code)

        # 设置超时时间
        TIMEOUT = 30

        # 获取输出结果
        output = []
        while True:
            try:
                msg = client.get_iopub_msg(timeout=TIMEOUT)
                msg_type = msg['header']['msg_type']
                content = msg['content']

                if msg_type == 'stream':
                    output.append(content['text'])
                elif msg_type == 'execute_result':
                    if 'text/plain' in content.get('data', {}):
                        output.append(content['data']['text/plain'])
                elif msg_type == 'error':
                    return "ERROR:\n" + '\n'.join(content['traceback'])
                elif msg_type == 'status' and content['execution_state'] == 'idle':
                    break

            except Exception as e:
                logging.error(f"获取输出时发生错误: {str(e)}")
                break

        return '\n'.join(output) if output else "No output"

    except Exception as e:
        logging.error(f"代码执行发生错误: {str(e)}")
        return f"Exception occurred: {str(e)}"


def model_execute_main(command):
    """主函数:创建内核、执行代码并清理资源"""
    kernel_manager = None
    client = None

    try:
        # 创建新内核
        kernel_manager, client = start_new_kernel()
        logging.info(f"正在执行代码: {command}")

        # 执行代码并获取结果
        result = run_code(command, client)
        return result

    except Exception as e:
        logging.error(f"执行过程发生错误: {str(e)}")
        return f"Execution failed: {str(e)}"

    finally:
        # 清理资源
        if client:
            try:
                client.stop_channels()
            except Exception as e:
                logging.error(f"停止通道时发生错误: {str(e)}")

        if kernel_manager:
            try:
                kernel_manager.shutdown_kernel()
            except Exception as e:
                logging.error(f"关闭内核时发生错误: {str(e)}")

        del client
        del kernel_manager


if __name__ == "__main__":
    # 测试代码
    test_code = '''
import math
print("pi =", round(math.pi, 2))
'''
    test_code = """
import pandas as pd
import warnings

warnings.simplefilter(action='ignore', category=Warning)

pd.set_option('display.max_columns', None)
pd.set_option('display.max_rows', None)

file_path = r"D:/Development/Pin_HW06/Excel/output/复杂表头_clean.xlsx"

try:
    xls = pd.ExcelFile(file_path)
    for sheet_name in xls.sheet_names:
        try:
            df = pd.read_excel(file_path, sheet_name=sheet_name)
        except Exception as read_err:
            print(f"读取工作表 '{sheet_name}' 时出错: {read_err}")
            continue

        required_columns = [
            '产品信息-产品名称',
            '产品信息-产品编号',
            '销售数据-销售额',
            '销售数据-数量'
        ]

        if not all(col in df.columns for col in required_columns):
            # 跳过不符合预期结构的工作表
            continue

        # 1) 筛选产品名称包含“苹果”的记录
        mask_apple = df['产品信息-产品名称'].astype(str).str.contains('苹果', na=False)
        apple_df = df.loc[mask_apple].copy()

        if apple_df.empty:
            continue

        # 2) 使用销售额与销售数量计算单位价格（数值转换）
        apple_df['销售数据-销售额'] = pd.to_numeric(apple_df['销售数据-销售额'], errors='coerce')
        apple_df['销售数据-数量'] = pd.to_numeric(apple_df['销售数据-数量'], errors='coerce')

        apple_df = apple_df.dropna(subset=['销售数据-销售额', '销售数据-数量'])

        for _, row in apple_df.iterrows():
            name = row['产品信息-产品名称']
            code = row['产品信息-产品编号']
            sales = row['销售数据-销售额']
            qty = row['销售数据-数量']

            unit_price_str = "无法计算"
            try:
                if pd.notna(sales) and pd.notna(qty) and qty != 0:
                    unit_price = float(sales) / float(qty)
                    unit_price_str = f"≈{unit_price:.2f}"
            except Exception:
                unit_price_str = "无法计算"

            # 3) 输出信息
            print(f"产品名称: {name}, 产品编号: {code}, 销售额: {sales}, 销售数量: {qty}, 单位价格: {unit_price_str}")  

        # 5) 数据溯源信息（使用了哪些列、筛选条件、匹配的行索引）
        print("数据溯源信息:")
        print(f"  表名: {sheet_name} (工作表)")
        print(f"  使用列: {required_columns}")
        matched_indices = apple_df.index.tolist()
        print(f"  匹配的原始行索引: {matched_indices}")

except FileNotFoundError as fnf_err:
    print(f"文件未找到: {fnf_err}")
except Exception as err:
    print(f"处理过程中发生错误: {err}")
    """
    res = model_execute_main(test_code)
    print(res)