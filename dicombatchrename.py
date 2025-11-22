import pydicom
import os
import shutil

# =========================================================================
# ⚠️ 1. 替换为您的原始 DICOM 文件夹路径，这个文件夹应该包含所有 Study 的 DICOM 文件。
ROOT_DICOM_PATH = r"D:\实验数据\核磁\250930疗效实验核磁"
# =========================================================================

print("--- 开始 V19.0 外部 DICOM 文件修改 ---")
print(f"目标根目录: {ROOT_DICOM_PATH}")

modified_count = 0
error_count = 0

if not os.path.isdir(ROOT_DICOM_PATH):
    print(f"错误：路径不存在或不是目录: {ROOT_DICOM_PATH}")
    # sys.exit(1) # 如果在 Slicer 外部运行，不需要 sys 库

# 遍历根目录下的所有文件和子目录
for root, _, files in os.walk(ROOT_DICOM_PATH):
    for filename in files:
        file_path = os.path.join(root, filename)

        # 假设文件没有后缀名或后缀名为 .dcm
        if not (filename.endswith('.dcm') or '.' not in filename):
            continue

        try:
            # 尝试读取 DICOM 文件
            ds = pydicom.dcmread(file_path, force=True)

            # 检查 Study ID (0020,0010) 是否存在，这是您需要的 'No. 100' 等
            study_id = ds.get('StudyID', None)

            # 备用：检查 Accession Number (0008,0050)
            if not study_id or study_id.strip() == "":
                study_id = ds.get('AccessionNumber', None)

            # 检查 Study Date (0008,0020)
            study_date = ds.get('StudyDate', '')

            if study_id and study_id.strip():
                # 构建新的 Study Description: No. 100 (20250928)
                new_description = f"{study_id.strip()} ({study_date})"

                # 备份原始文件（可选但推荐）
                backup_path = file_path + ".bak"
                if not os.path.exists(backup_path):
                    shutil.copyfile(file_path, backup_path)

                # 修改 Study Description (0008,1030)
                ds.StudyDescription = new_description

                # 保存修改后的文件，覆盖原始文件
                ds.save_as(file_path)
                modified_count += 1

        except pydicom.errors.InvalidDicomError:
            # 忽略非 DICOM 文件
            pass
        except Exception as e:
            error_count += 1
            print(f"处理文件 {file_path} 失败: {e}")

print(f"\n--- 外部修改完成 ---")
print(f"成功修改了 {modified_count} 个 DICOM 文件。")
print(f"失败了 {error_count} 个文件。")

print("\n[下一步操作]")
print("1. **重新启动 3D Slicer。**")
print("2. 切换到 DICOM 模块，将原始数据文件夹重新导入。")
print("3. Study 节点现在应该显示为您需要的 Study ID 名称。")