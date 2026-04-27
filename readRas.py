import os
import numpy as np
import matplotlib.pyplot as plt

def load_xrd_ref(keys=None, base_dir='/Users/sean/Library/CloudStorage/OneDrive-UCSanDiego/FRG_sean/Synology/XRD MISC/XRD-data'):
    """
    載入 XRD 參考資料。
    
    Parameters
    ----------
    keys : list or None
        指定要載入的材料名稱，None 則載入全部。
        例如：['hfo2_ortho', 'tio2_rutile', 'tin_cubic']
    base_dir : str
        XRD 資料的根目錄路徑
    
    Returns
    -------
    datasets : list of (np.ndarray, str)
        [(data, label), ...] 可直接用於畫圖
    """
    catalog = {
        'hfo2_ortho'  : ('HfO2-o-Pca21/HfO2-o-Pca21.xy',       'HfO$_2$ Orthorhombic'),
        'hfo2_mono'   : ('HfO2-m-P21c/HfO2-m-P21c.xy',          'HfO$_2$ Monoclinic'),
        'hfo2_tetra'  : ('HfO2-t-P42nmc/HfO2-t-P42nmc.xy',      'HfO$_2$ Tetragonal'),
        'hfo2_rhom'  : ('HfO2-r-P213/HfO2-r-P213.xy',          'HfO$_2$ Rhombohedral'),
        'tio2_rutile' : ('TiO2-rutile/TiO2-rutile.xy',           'TiO$_2$ Rutile(tetra)'),
        'tio2_anatase': ('TiO2-anatase/TiO2-anatase.xy',         'TiO$_2$ Anatase(tetra)'),
        'tio2_ortho'  : ('TiO2-o/TiO2-o.xy',                    'TiO$_2$ Brookite(ortho)'),
        'tio2_mono'   : ('TiO2-m/TiO2-m.xy',                    'TiO$_2$ Monoclinic'),
        'tin_cubic'   : ('TiN-c-Fm3m/TiN-cubic.xy',             'TiN Cubic'),
        'W_cubic'     : ('W-mp91-Cubic/W-mp91-Cubic.xy',        'W_Cubic')
    }

    selected_keys = keys if keys is not None else list(catalog.keys())

    Ref_datasets = []
    for key in selected_keys:
        if key not in catalog:
            print(f'[警告] 未知的 key，已跳過：{key}')
            continue
        rel_path, label = catalog[key]
        full_path = os.path.join(base_dir, rel_path)
        try:
            data = np.loadtxt(full_path)
            Ref_datasets.append((data, label))
        except FileNotFoundError:
            print(f'[警告] 找不到檔案，已跳過：{full_path}')

    return Ref_datasets

def load_mixed_ras(filename):
    """
    goes through and extracts data directly from ras files (cuts out header and footer, not important)
    the macro wrote for me. (Thank you Dr. Connor Dolan!) 
    """
    with open(filename, 'rb') as f: # open in binary mode
        content = f.read() # read entire file as bytes
    
    # Try to decode, replacing problematic bytes
    try:
        text_content = content.decode('utf-8', errors='replace')
    except:
        text_content = content.decode('latin1', errors='replace')
    
    lines = text_content.split('\n') # split into lines
    
    # Extract only numeric lines
    numeric_data = []
    for line in lines:
        line = line.strip() # Remove leading/trailing whitespace
        if line and not line.startswith(('#', '!', '%', 'NCOLS', 'NROWS')):  # Common header indicators
            try:
                # Try to parse as numbers
                values = [float(x) for x in line.split()]
                if values:  # Only add if we got numbers
                    numeric_data.append(values)
            except ValueError:
                continue  #Skip non-numeric lines
    
    return np.array(numeric_data)



def plot_omega_scans(folderPath, fidsLoop_omega):
    """
    Load and plot omega scans without overwriting.
    Each scan is stored with a unique key: temperature_scanID (e.g., 400c_1).
    
    Returns:
        omega_scans (dict): key -> numpy array
        omega_scan_files (dict): key -> original filename
    """
    
    omega_scans = {}
    omega_scan_files = {}

    # Load data
    for fid in fidsLoop_omega:
        full_path = os.path.join(folderPath, fid)

        parts = fid.lower().replace('.ras', '').split('-')
        temp = parts[2]        # e.g., 400c
        scan_id = parts[-1]    # e.g., 1, 2

        scan_key = f"{temp}_{scan_id}"   # 400c_1

        omega_scans[scan_key] = load_mixed_ras(full_path)
        omega_scan_files[scan_key] = fid

    print("omega scan keys:", omega_scans.keys())

    # Sort by temperature then scan number
    ordered_keys = sorted(
        omega_scans.keys(),
        key=lambda k: (
            int(k.split('_')[0].replace('c','')),
            int(k.split('_')[1])
        )
    )

    # Plot
    plt.figure(figsize=(6,5))

    for key in ordered_keys:
        arr = omega_scans[key]
        plt.plot(arr[:,0], arr[:,1], label=key.upper())

    plt.xlabel("Omega (deg)")
    plt.ylabel("Intensity (a.u.)")
    plt.title("Omega scans")
    plt.legend(fontsize=8)
    plt.tight_layout()
    plt.show()

    return omega_scans, omega_scan_files

def print_xyrange(key, data):

    """
    Print x and y range of one dataset.
    """
    x, y = data[key][:,0], data[key][:,1]
    print(f"{key}: x range = [{x.min():.2f}, {x.max():.2f}], y range = [{y.min():.2f}, {y.max():.2f}]")

    return (x.min(), x.max()), (y.min(), y.max())

def findOverWriteData(file_ids, folder_path, key_index=2, scan_type=""):
    RED = "\033[91m"
    RESET = "\033[0m"
    
    data_dict = {}
    source_dict = {}

    for fid in file_ids:
        full_path = os.path.join(folder_path, fid)
        tempKey = fid.split('-')[key_index]

        if tempKey in data_dict:
            print(f"{RED}[Warning][{scan_type}] '{fid}' overwrote the previous file: '{source_dict[tempKey]}' (key={tempKey}){RESET}")

        data_dict[tempKey] = load_mixed_ras(full_path)
        source_dict[tempKey] = fid

    return data_dict, source_dict
