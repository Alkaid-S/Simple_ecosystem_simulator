import random
import time

DV = "-----"

def log_out(message:str, msg_type:int = 1):
    match msg_type:
        case 1:
            msg_t = "INFO"
        case 2:
            msg_t = "ERROR"
        case _:
            msg_t = "UNKNOW"
    print(f"[{msg_t}][{time.strftime('%H:%M:%S', time.localtime())}]|{message}")


class Environments:
    # 这个类负责处理存储：有机物、无机物等物质
    # ！！！每个系统中只应该有1个该类实例，要不然……
    def __init__(self, organic = 400, inorganic = 1000, detritus = 100):
        self.organic = organic      # 有机物
        self.inorganic = inorganic  # 无机物
        self.detritus = detritus    # 凋落有机物（尸体粪便等）


    def reduce_inorganic(self, amount) -> tuple[int, int]:     # 提取无机物
        if amount <= self.inorganic:
            self.inorganic -= amount
            return amount, self.inorganic
        else:
            res = self.inorganic
            self.inorganic = 0
            return res, self.inorganic


    def add_inorganic(self, amount) -> int:
        self.inorganic += amount
        return self.inorganic


    def reduce_organic(self, amount) -> int:
        self.organic -= amount
        return self.organic


    def add_organic(self, amount) -> int:
        self.organic += amount
        return self.organic


    def add_detritus(self, amount) -> int:
        self.detritus += amount
        return self.detritus

    def print_db(self):
        log_out(f"有机物：{self.organic}")
        log_out(f"无机物：{self.inorganic}")
        log_out(f"凋落有机物：{self.detritus}")
        log_out(f"总物质量：{self.organic + self.inorganic + self.detritus}")
        log_out(DV)





class Organism:
    # 这个类负责生物相关数据存储的模板，一般不会被直接创建实例，
    # 会由 “生产者”、“消费者”、“分解者” 继承。
    # 该类创建的实例无法正常运行，因为没有生物只会消耗不会吃。
    def __init__(self, name, instance, config:dict=None):
        if config is None:
            config = {"species_type": 1, "adult_count": 100, "juvenile": [],
                      "growth_cycle": 2, "body_mass": 1, "repro_rate": 0.05, "repro_cycle": 2,
                      "repro_energy": 5, "energy_pool": 400, "consume_rate": 1,
                      "conversion_efficiency": 0.9, "natural_death_rate":0.05}
        self.name = name                    # 物种名
        self.instance = instance            # 环境实例，也可以从这里面调用物种数量
        self.config = config                # 存放生物的各个信息

        # 下面开始赋值
        try:
            self.species_type = self.config['species_type']
            self.adult_count = self.config['adult_count']
            self.juvenile = self.config['juvenile']
            # 需要注意的是，在本程序中，幼体未成熟之前，不参与光合作用，也不占据body_mass所代表的有机物
            self.growth_cycle = self.config['growth_cycle']
            self.body_mass = self.config['body_mass']
            self.repro_rate = self.config['repro_rate']
            self.repro_cycle = self.config['repro_cycle']
            self.repro_energy = self.config['repro_energy']
            self.energy_pool = self.config['energy_pool']
            self.consume_rate = self.config['consume_rate']
            self.conversion_efficiency = self.config['conversion_efficiency']
            self.natural_death_rate = self.config['natural_death_rate']

            self.repro_cycle_index = 0      # 繁衍轮次指标
            self.juvenile = [0 for i in range(self.growth_cycle)]   # 幼体


            # log_out(self.juvenile)

            log_out(f"生物：{self.name}，基本信息导入完成。")
            log_out(DV)
        except KeyError as e:
            log_out(str(e))
            log_out('有必要基本参数未填写，请检查',2)
            raise ValueError


    def get_count(self):
        return self.adult_count + sum(self.juvenile)


    def grow(self):
        temp_juvenile = self.juvenile.copy()
        need_energy = self.juvenile[0] * self.body_mass
        if need_energy <= self.energy_pool:
            self.energy_pool -= self.juvenile[0] * self.body_mass
            self.adult_count += self.juvenile[0]
            log_out(f"有{self.juvenile[0]}的{self.name}成长为成体，目前成体数量{self.adult_count}，"
                  f"消耗{self.juvenile[0] * self.body_mass}能量,剩余{self.energy_pool}能量（有机物）。")
        else:
            ac_grow = self.energy_pool // self.body_mass
            log_out(f"成长需求能量{need_energy}，实际能量{self.energy_pool}，"
                  f"实际有{ac_grow}个{self.name}成长为成体，目前成体数量{self.adult_count}。")
            self.energy_pool -= ac_grow * self.body_mass
            self.adult_count += ac_grow
            self.juvenile[0] -= ac_grow

            if self.growth_cycle > 1:
                self.juvenile[1] += self.juvenile[0]
            else:
                self.juvenile.append(self.juvenile[0])
            log_out(f"有{self.juvenile[0]}个幼体{self.name}暂停成熟。")
        if self.growth_cycle > 1:
            self.juvenile[:] = self.juvenile[1:] + [0]
        else:
            self.juvenile = [self.juvenile[-1]]
        log_out(f"当前{self.name}的幼体：{temp_juvenile} --> {self.juvenile}。")
        log_out(DV)


    def metabolize(self):           # 这里忽略了幼体的能量消耗，因为实际生活中会消耗，但在程序中，会有浮点精度问题
        log_out(f"正在进行{self.name}的代谢")
        supply_quantity = int(self.energy_pool // self.consume_rate)
        log_out(f"当前能量池：{self.energy_pool}，可供给：{supply_quantity}个{self.name}成体，实际有{self.adult_count}个成体")
        if supply_quantity >= self.adult_count:
            self.energy_pool -= self.adult_count * self.consume_rate
            self.instance.reduce_organic(self.adult_count * self.consume_rate)
            self.instance.add_inorganic(self.adult_count * self.consume_rate)

            log_out(f"代谢完成，消耗{self.adult_count * self.consume_rate}能量（有机物），"
                  f"目前能量池剩余：{self.energy_pool}能量（有机物）")
            log_out(DV)

        else:
            starvation_death = self.adult_count - supply_quantity

            self.energy_pool -= supply_quantity * self.consume_rate
            self.instance.reduce_organic(supply_quantity * self.consume_rate)
            self.instance.add_inorganic(supply_quantity * self.consume_rate)

            dead_count = starvation_death * self.body_mass
            self.adult_count -= starvation_death
            self.instance.add_detritus(dead_count)
            self.instance.reduce_organic(dead_count)

            log_out(f"有{starvation_death}的{self.name}缺失能量（有机物），死亡，增加{dead_count}凋落有机物。")

            log_out(f"代谢完成，消耗{self.adult_count * self.consume_rate}能量（有机物），"
                  f"目前能量池剩余：{self.energy_pool}能量（有机物）")
            log_out(f"剩余{self.adult_count}个成年{self.name}")
            log_out(DV)


    def reproduce(self):
        self.repro_cycle_index += 1
        if self.repro_cycle_index != self.repro_cycle:
            log_out(f"未达到繁衍轮次（{self.repro_cycle_index}/{self.repro_cycle}）")
            log_out(DV)
            return
        else:
            self.repro_cycle_index = 0
            temp_juvenile = self.juvenile.copy()
            max_repro_count = int(self.adult_count * self.repro_rate)
            actual_repro_count = min(max_repro_count, self.energy_pool // self.repro_energy)

            if actual_repro_count == 0:
                log_out(f"当前能量{self.energy_pool}，不足以繁衍。")
                log_out(DV)
                return
            log_out(f"当前能量{self.energy_pool}，计划繁衍{actual_repro_count}个{self.name}，"
                  f"最大可以繁衍{max_repro_count}个{self.name}")
            self.juvenile[-1] += actual_repro_count
            # 标注一下，这里的幼体在长成之后会消耗其所需的能量，所以说能量池应没有变化。
            # 但是繁衍动作本身需要消耗能量，所以算做一次额外的代谢。
            temp_1 = actual_repro_count * (self.repro_energy - self.body_mass)
            self.energy_pool -= temp_1
            self.instance.reduce_organic(temp_1)
            self.instance.add_inorganic(temp_1)
            log_out(f"繁衍完成，消耗{temp_1}的能量（有机物）用于繁衍，幼体成长为成体后，"
                  f"将会消耗{actual_repro_count * self.body_mass}点能量（有机物）")
            log_out(f"当前{self.name}的幼体：{temp_juvenile} --> {self.juvenile}")
        log_out(DV)


    def natural_death(self):
        a = random.randint(0, 10)
        if a > 3:
            death_toll = int(self.adult_count * self.natural_death_rate)
            self.adult_count -= death_toll
            self.instance.reduce_organic(death_toll * self.body_mass)
            self.instance.add_detritus(death_toll * self.body_mass)
            log_out(f"有{death_toll}的{self.name}自然死亡，目前成年{self.name}总数：{self.adult_count}。")
            log_out(DV)
        else:
            log_out(f"本轮{self.name}未产生自然死亡，剩余成体{self.adult_count}")
            log_out(DV)



class Producer(Organism):
    def __init__(self, name, instance, config:dict=None):
        super().__init__(name, instance, config)
        try:
            self.photosynthesis_speed = self.config["photosynthesis_speed"]
            log_out(f"生物：{self.name}，已被认证为生产者（Producer），信息导入成功。")
            log_out(DV)
        except KeyError as e:
            log_out(str(e))
            log_out("有必要生产者参数未填写，请检查。", 2)
            log_out(DV)
            raise ValueError


    def photosynthesis(self):
        t_energy_pool = self.energy_pool
        t_inorganic = self.instance.inorganic
        t_organic = self.instance.organic
        t_detritus = self.instance.detritus
        log_out(f"正在进行{self.name}的光合作用。"
                f"当前速率{self.photosynthesis_speed}。能量转化效率{self.conversion_efficiency:.0%}。")
        individual_consumption = self.photosynthesis_speed * self.body_mass
        supply_quantity = int(self.instance.inorganic // individual_consumption)
        log_out(
            f"当前环境无机物总量：{self.instance.inorganic}，"
            f"可供给：{supply_quantity}个{self.name}成体，实际有{self.adult_count}个成体")

        actual_adults = min(supply_quantity, self.adult_count)
        cost_temp = int(actual_adults * individual_consumption)
        get_temp = int(cost_temp * self.conversion_efficiency)
        waste_temp = cost_temp - get_temp
        self.instance.reduce_inorganic(cost_temp)
        self.energy_pool += get_temp
        self.instance.add_organic(get_temp)
        self.instance.add_detritus(waste_temp)

        log_out(f"光合作用完成，实际消耗{cost_temp}点无机物，制造{get_temp}点能量（有机物）")
        log_out(f"有{waste_temp}（{waste_temp / cost_temp:.2%}）点制造的有机物在过程中被浪费，成为凋落有机物。")
        log_out(f"目前能量池：{t_energy_pool} -> {self.energy_pool}点能量（有机物）。")
        log_out(f"目前环境无机物：{t_inorganic} -> {self.instance.inorganic}。")
        log_out(f"目前环境有机物：{t_organic} -> {self.instance.organic}。")
        log_out(f"目前环境凋落有机物：{t_detritus} -> {self.instance.detritus}。")
        log_out(DV)











config1 = {"species_type": 1, "adult_count": 200, "juvenile": [],
                      "growth_cycle": 2, "body_mass": 1, "repro_rate": 0.4, "repro_cycle": 2,
                      "repro_energy": 4, "energy_pool": 300, "consume_rate": 1,
                      "conversion_efficiency": 0.8, "natural_death_rate": 0.05, "photosynthesis_speed": 2}
all_organic = config1["adult_count"] * config1["body_mass"] + config1["energy_pool"]
eee = Environments(organic= all_organic)
aaa = Producer("grass", eee, config1)
aaa.instance.print_db()
aaa.photosynthesis()
# aaa.metabolize()
# aaa.reproduce()
# aaa.reproduce()
# aaa.grow()
# aaa.grow()
# aaa.natural_death()
aaa.instance.print_db()

# '''目前问题：生物本身居然不占有机物，需要加一个参数'''(12.13已解决)
# """Producer 的 conversion_efficiency 目前未参与计算"""(12.19已解决)
