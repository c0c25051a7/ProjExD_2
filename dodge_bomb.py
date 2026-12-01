import math
import os
import random
import sys
import time
import pygame as pg


WIDTH, HEIGHT = 1100, 650
DELTA = {
    pg.K_UP: (0, -5),
    pg.K_DOWN: (0, +5),
    pg.K_LEFT: (-5, 0),
    pg.K_RIGHT: (+5, 0),
}
os.chdir(os.path.dirname(os.path.abspath(__file__)))


def check_bound(rct: pg.Rect) -> tuple[bool, bool]:
    """
    引数：こうかとんRectかばくだんRect（surfaceじゃない）
    戻り値：タプル（横方向判定結果，縦方向判定結果）
    画面内ならTrue,画面外ならFalse
    """
    yoko, tate = True, True
    if rct.left < 0 or WIDTH < rct.right:  # 横方向判定
        yoko = False
    if rct.top < 0 or HEIGHT < rct.bottom:  # 縦方向判定
        tate = False
    return yoko, tate


def gameover(screen: pg.Surface) -> None:
    """
    ゲームオーバー時に半透明の黒画面と「Game Over」・泣いているこうかとんを5秒間表示する
    引数：画面Surface
    戻り値：なし
    """
    bo_img = pg.Surface((WIDTH, HEIGHT))
    pg.draw.rect(bo_img, (0, 0, 0), pg.Rect(0, 0, WIDTH, HEIGHT))
    bo_img.set_alpha(200)  # 半透明に設定
    fonto = pg.font.Font(None, 80)
    txt = fonto.render("Game Over", True, (255, 255, 255))
    txt_rct = txt.get_rect(center=(WIDTH // 2, HEIGHT // 2))
    bo_img.blit(txt, txt_rct)
    kk_cry_img = pg.transform.rotozoom(pg.image.load("fig/8.png"), 0, 0.9)
    bo_img.blit(kk_cry_img, [WIDTH // 2 - 200, HEIGHT // 2 - 30])
    bo_img.blit(kk_cry_img, [WIDTH // 2 + 160, HEIGHT // 2 - 30])
    screen.blit(bo_img, [0, 0])
    pg.display.update()
    time.sleep(5)


def init_bb_imgs() -> tuple[list[pg.Surface], list[int]]:
    """
    サイズの異なる爆弾Surfaceを要素としたリストと加速度リストを返す
    引数：なし
    戻り値：タプル（爆弾Surfaceのリスト，加速度のリスト）
    """
    bb_imgs = []
    for r in range(1, 11):
        bb_img = pg.Surface((20 * r, 20 * r))
        pg.draw.circle(bb_img, (255, 0, 0), (10 * r, 10 * r), 10 * r)
        bb_img.set_colorkey((0, 0, 0))
        bb_imgs.append(bb_img)
    bb_accs = [a for a in range(1, 11)]
    return bb_imgs, bb_accs


def get_kk_imgs() -> dict[tuple[int, int], pg.Surface]:
    """
    移動量の合計値タプルに対応する向きのこうかとん画像Surfaceの辞書を返す
    引数：なし
    戻り値：辞書（キー：移動量タプル，値：画像Surface）
    """
    kk_img0 = pg.image.load("fig/3.png")
    kk_img = pg.transform.flip(kk_img0, True, False)  # 右向き（反転）
    return {
        (0, 0): pg.transform.rotozoom(kk_img0, 0, 0.9),      # 静止（左向き）
        (-5, 0): pg.transform.rotozoom(kk_img0, 0, 0.9),     # 左
        (-5, -5): pg.transform.rotozoom(kk_img0, -45, 0.9),  # 左上
        (0, -5): pg.transform.rotozoom(kk_img, 90, 0.9),     # 上
        (+5, -5): pg.transform.rotozoom(kk_img, 45, 0.9),    # 右上
        (+5, 0): pg.transform.rotozoom(kk_img, 0, 0.9),      # 右
        (+5, +5): pg.transform.rotozoom(kk_img, -45, 0.9),   # 右下
        (0, +5): pg.transform.rotozoom(kk_img, -90, 0.9),    # 下
        (-5, +5): pg.transform.rotozoom(kk_img0, 45, 0.9),   # 左下
    }


def calc_orientation(org: pg.Rect, dst: pg.Rect,
                     current_xy: tuple[float, float]) -> tuple[float, float]:
    """
    orgから見てdstがある方向ベクトルを計算し，ノルムが√50になるよう正規化して返す
    距離が300未満の場合は慣性としてcurrent_xyをそのまま返す
    引数：org（爆弾Rect），dst（こうかとんRect），current_xy（現在の移動方向タプル）
    戻り値：正規化後の方向ベクトルタプル(vx, vy)
    """
    dx = dst.centerx - org.centerx
    dy = dst.centery - org.centery
    norm = math.sqrt(dx ** 2 + dy ** 2)
    if norm < 300:
        return current_xy
    vx = dx / norm * math.sqrt(50)
    vy = dy / norm * math.sqrt(50)
    return vx, vy


def main():
    pg.display.set_caption("逃げろ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    bg_img = pg.image.load("fig/pg_bg.jpg")    
    kk_imgs = get_kk_imgs()
    kk_img = kk_imgs[(0, 0)]
    kk_rct = kk_img.get_rect()
    kk_rct.center = 300, 200

    bb_imgs, bb_accs = init_bb_imgs()
    bb_rct = bb_imgs[0].get_rect()
    bb_rct.centerx = random.randint(0, WIDTH)
    bb_rct.centery = random.randint(0, HEIGHT)
    vx, vy = +5, +5

    clock = pg.time.Clock()
    tmr = 0
    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT: 
                return
        if kk_rct.colliderect(bb_rct):  # こうかとんと爆弾が衝突したら
            gameover(screen)
            return
        screen.blit(bg_img, [0, 0]) 

        key_lst = pg.key.get_pressed()
        sum_mv = [0, 0]
        # if key_lst[pg.K_UP]:
        # sum_mv[1] -= 5
        # if key_lst[pg.K_DOWN]:
        # sum_mv[1] += 5
        # if key_lst[pg.K_LEFT]:
        # sum_mv[0] -= 5
        # if key_lst[pg.K_RIGHT]:
        # sum_mv[0] += 5

        for key, mv in DELTA.items():
            if key_lst[key]:
                sum_mv[0] += mv[0]  # 横
                sum_mv[1] += mv[1]  # 縦
        kk_rct.move_ip(sum_mv)

        if check_bound(kk_rct) != (True, True):
            kk_rct.move_ip(-sum_mv[0], -sum_mv[1])  # 更新前の位置に戻す
        kk_img = kk_imgs[tuple(sum_mv)]
        screen.blit(kk_img, kk_rct)

        vx, vy = calc_orientation(bb_rct, kk_rct, (vx, vy))
        avx = vx * bb_accs[min(tmr // 500, 9)]
        avy = vy * bb_accs[min(tmr // 500, 9)]
        bb_img = bb_imgs[min(tmr // 500, 9)]
        bb_rct.width = bb_img.get_rect().width
        bb_rct.height = bb_img.get_rect().height
        bb_rct.move_ip(avx, avy)
        yoko, tate = check_bound(bb_rct)
        if not yoko:  # 横にでていたら
            vx *= -1  # 符号反転
        if not tate:  # 縦にでていたら
            vy *= -1  # 符号反転
        screen.blit(bb_img, bb_rct)
        pg.display.update()
        tmr += 1
        clock.tick(50)


if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()
