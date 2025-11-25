from pico2d import *

import random
import math
import game_framework
import game_world
import common
from behavior_tree import BehaviorTree, Action, Sequence, Condition, Selector


# zombie Run Speed
PIXEL_PER_METER = (10.0 / 0.3)  # 10 pixel 30 cm
RUN_SPEED_KMPH = 10.0  # Km / Hour
RUN_SPEED_MPM = (RUN_SPEED_KMPH * 1000.0 / 60.0)
RUN_SPEED_MPS = (RUN_SPEED_MPM / 60.0)
RUN_SPEED_PPS = (RUN_SPEED_MPS * PIXEL_PER_METER)

# zombie Action Speed
TIME_PER_ACTION = 0.5
ACTION_PER_TIME = 1.0 / TIME_PER_ACTION
FRAMES_PER_ACTION = 10.0

animation_names = ['Walk', 'Idle']


class Zombie:
    images = None

    def load_images(self):
        if Zombie.images == None:
            Zombie.images = {}
            for name in animation_names:
                Zombie.images[name] = [load_image("./zombie/" + name + " (%d)" % i + ".png") for i in range(1, 11)]
            Zombie.font = load_font('ENCR10B.TTF', 40)
            Zombie.marker_image = load_image('hand_arrow.png')


    def __init__(self, x=None, y=None):
        self.x = x if x else random.randint(100, 1180)
        self.y = y if y else random.randint(100, 924)
        self.load_images()
        self.dir = 0.0      # radian 값으로 방향을 표시
        self.speed = 0.0
        self.frame = random.randint(0, 9)
        self.state = 'Idle'
        self.ball_count = 0


        self.tx, self.ty = 1000, 1000
        # 여기를 채우시오.

        self.build_behavior_tree()

        self.patrol_locations = [(43,274), (1118,274), (1050,494), (575,804), (235,991), (575, 804), (1050,494), (1118, 274)]
        self.loc_no = 0

    def get_bb(self):
        return self.x - 50, self.y - 50, self.x + 50, self.y + 50


    def update(self):
        self.frame = (self.frame + FRAMES_PER_ACTION * ACTION_PER_TIME * game_framework.frame_time) % FRAMES_PER_ACTION
        # fill here
        self.bt.run()


    def draw(self):
        if math.cos(self.dir) < 0:
            Zombie.images[self.state][int(self.frame)].composite_draw(0, 'h', self.x, self.y, 100, 100)
        else:
            Zombie.images[self.state][int(self.frame)].draw(self.x, self.y, 100, 100)
        self.font.draw(self.x - 10, self.y + 60, f'{self.ball_count}', (0, 0, 255))
        Zombie.marker_image.draw(self.tx+25, self.ty-25)
        draw_circle(self.x, self.y, int(7.0 * PIXEL_PER_METER))



        draw_rectangle(*self.get_bb())

    def handle_event(self, event):
        pass

    def handle_collision(self, group, other):
        if group == 'zombie:ball':
            self.ball_count += 1


    def set_target_location(self, x=None, y=None):
        # 여기를 채우시오.
        if x is None or y is None:
            raise ValueError('목적 위치가 설정되어야 합니다')
        self.tx, self.ty = x, y
        return BehaviorTree.SUCCESS # 목적지 설정 성공



    # 거리비교 함수
    def distance_less_than(self, x1, y1, x2, y2, r):
        # 여기를 채우시오.
        distance = math.sqrt((x1 - x2) ** 2 + (y1 - y2) ** 2)
        return distance < PIXEL_PER_METER * r
        pass



    def move_little_to(self, tx, ty):
        # 여기를 채우시오.
        distance = RUN_SPEED_PPS * game_framework.frame_time
        self.dir = math.atan2(ty - self.y, tx - self.x)  # 각도 구하기
        self.x += distance * math.cos(self.dir)
        self.y += distance * math.sin(self.dir)
        pass

    def move_back_from(self, tx, ty):
        distance = RUN_SPEED_PPS * game_framework.frame_time
        self.dir = math.atan2(ty - self.y, tx - self.x)  # 각도 구하기
        self.x -= distance * math.cos(self.dir)
        self.y -= distance * math.sin(self.dir)
        pass


    def move_to(self, r=0.5):
        # 여기를 채우시오.
        self.state = 'Walk' # 디버그 출력 용도
        self.move_little_to(self.tx, self.ty) # 목적지로 조금 이동
        if self.distance_less_than(self.tx, self.ty, self.x, self.y, r):
            return BehaviorTree.SUCCESS
        else:
            return BehaviorTree.RUNNING
        pass



    def set_random_location(self):
        # 여기를 채우시오.
        self.tx, self.ty = random.randint(100, 800), random.randint(100, 800)
        return BehaviorTree.SUCCESS  # 목적지 설정 성공
        pass


    def if_boy_nearby(self, distance):
        # 여기를 채우시오.
        if self.distance_less_than(common.boy.x, common.boy.y, self.x, self.y, distance):
            return BehaviorTree.SUCCESS
        else:
            return BehaviorTree.FAIL


    def move_to_boy(self, r=0.5):
        # 여기를 채우시오.
        self.state = 'Walk'
        self.move_little_to(common.boy.x, common.boy.y)
        if self.distance_less_than(common.boy.x, common.boy.y, self.x, self.y, r):
            return BehaviorTree.SUCCESS
        else:
            return BehaviorTree.RUNNING

    def run_from_boy(self, r=0.5):
        # 여기를 채우시오.
        self.state = 'Walk'
        self.move_back_from(common.boy.x, common.boy.y)
        if not self.distance_less_than(common.boy.x, common.boy.y, self.x, self.y, r):
            return BehaviorTree.SUCCESS
        else:
            return BehaviorTree.RUNNING


    def get_patrol_location(self):
        # 여기를 채우시오.
        self.tx, self.ty = self.patrol_locations[self.loc_no]
        self.loc_no = (self.loc_no + 1) % len(self.patrol_locations)
        return BehaviorTree.SUCCESS
        pass

    def check_ball_count(self):
        if self.ball_count > common.boy.ball_count:
            return BehaviorTree.SUCCESS
        else:
            return BehaviorTree.FAIL


    def build_behavior_tree(self):
        # 여기를 채우시오.
        # 목표 지점을 설정하는 액션 노드 생성 (1000, 1000)
        a1 = Action('Set target Location', self.set_target_location, 800, 800)
        # 목표로 이동하는 액션 노드 생성 (0.5 속도로 이동)
        a2 = Action('Move To Target', self.move_to, 0.5)
        move_to_target_sequence = Sequence('Move To Target', a1, a2)

        a3 = Action('Set Random Location', self.set_random_location)
        wander = Sequence('Wander', a3, a2)

        c1 = Condition('Is Boy Nearby', self.if_boy_nearby, 7)
        a4 = Action('Move to Boy', self.move_to_boy)
        chase_boy_if_nearby = Sequence('Chase Boy', c1, a4)

        chase_or_wander = Selector('Chase or Wander', chase_boy_if_nearby, wander)

        a5 = Action('Get Patrol Location', self.get_patrol_location)
        patrol = Sequence('Patrol', a5, a2)

        chase_or_patrol = Selector('Chase or Patrol', chase_boy_if_nearby, patrol)


        # 과제 부분
        c2 = Condition('Have More Ball', self.check_ball_count)
        # if_have_more_balls = Sequence('If Have More Balls', c2, a4)
        #
        # a6 = Action('Run from Boy', self.run_from_boy)
        #
        # check_ball_count_and_run_or_chase = Selector('Check Ball Count and Run or Chase', if_have_more_balls, a6)
        # if_find_boy = Sequence('If Find Boy', c1, check_ball_count_and_run_or_chase)
        #
        # root = if_not_find_boy_patrol = Selector('If Not Find Boy Patrol', if_find_boy, patrol)


        self.bt = BehaviorTree(root)
        pass


