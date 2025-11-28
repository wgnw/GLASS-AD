import json,datetime
import numpy as np
import random as rd
class DummyRawGen:
    def __init__(self):
        self.width = 0
        self.height = 0
        self.out_dir = ""
    def load_cfg(self,cfg_path:str):
        try:
            with open(cfg_path,"r",encoding="utf-8") as f:
                cfgs = json.load(f)
            self.width = cfgs["width"]
            self.height = cfgs["height"]
            self.out_dir = cfgs["out_dir"]
        except Exception as e:
            print(f"파일 열기 실패:{e}")
    def _generate_raw(self):
        x = np.linspace(0, rd.randint(124, 255), self.width, dtype=np.uint8)
        r = np.tile(x, (self.height, 1))
        y = np.linspace(0, rd.randint(124, 255), self.height, dtype=np.uint8)[:, None]
        g = np.tile(y, (1, self.width))
        b = np.flipud(r)
        arr = np.dstack([r, g, b])
        return arr.tobytes()
    def generate_by_count(self,count):
        last_name = ""
        name_count = 0
        for _ in range(count):
            gened_raw = self._generate_raw()
            now = datetime.datetime.now()
            time_name = now.strftime("%m%d_%H_%M_%S")
            if time_name == last_name:
                name_count += 1
            else:
                name_count = 0
            time_name += f"_{name_count}"
            with open(f"{self.out_dir}//{time_name}.raw","wb") as f:
                f.write(gened_raw)
            last_name = time_name[:-2]
if __name__ == "__main__":
    gen = DummyRawGen()
    gen.load_cfg("rawgen_cfg.json")
    gen.generate_by_count(10)