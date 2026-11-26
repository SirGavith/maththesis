from matplotlib.animation import FuncAnimation, PillowWriter

from mathy import *
from xkmodn import *


def print_information(N: int):
    print(f'N={N}')
    print(f'Units: {units(N)}')
    print(f'Primitive roots: {primitiveRoots(N)}')
    print(f'Inverses: {inverses(N)}')
    print(f'Orders: {orders(N)}')

def investigate_fixing_of_nonprime_n(N):
    print(f'N={N}')
    print('   '+' '.join([str(k) for k in range(1,N)]))
    for k_1 in range(1,N):
        for k_2 in range(1,N):
            if k_2 <= k_1: continue
            o_1 = order(k_1, N)
            o_2 = order(k_2, N)

            G = createGraph([k_1,k_2], N)
            G_1 = createGraph(k_1, N)
            G_2 = createGraph(k_2, N)

            # singlePlot(G)
            fix_num = fixing_number(G)
            # print(k_1, k_2)
            
            print(f'{k_1}, {k_2}: {fixing_number(G_1)}, {fixing_number(G_2)}; {fix_num}')

# Investigating n=p^t
def investiate_primepower_n():
    print(primitiveRoots(3))
    print(primitiveRoots(9))
    print(orders(27))
    print(primitiveRoots(27))
    multiPlot([1,2,3,4,5,6,7,8],[3,9,27])
    multiPlot([1,2,3,4,5,6,7,8],[3,9,27])

def investigating_power2_n(N):
    print(inverses(N))
    multiPlot([[2, 3], [2, 4], [2, 5], [2, 6]], [N])
    multiPlot([[3, 4],[3, 5],[3, 6]], [N])

    G = createGraph([6,10], N)
    print(fixing_number_set(G))
    singlePlot(G)

    multiPlot([1,2,3,4,5,6,7,8],[2,4,8,16])

#Investigating k_1+k_2=n
def investigating_antidiagonal():
    #N = 7
    # multiPlot([3,4,[3,4],2,5,[2,5],1,6,[1,6]],[7])

    # N = 11
    print_information(11)
    multiPlot([3,8,[3,8],2,9,[2,9]],[11])
    multiPlot([4,7,[4,7],5,6,[5,6]],[11])

    # N = 8
    multiPlot([1,7,[1,7],2,6,[2,6],3,5,[3,5]],[8])

    # N = 24
    # print(units(N))
    # print('5,19',fixing_number(createGraph([5,19],N)))
    # print('7,17',fixing_number(createGraph([7,17],N)))
    # print('11,13',fixing_number(createGraph([11,13],N)))

def compare_circulant_fixing(N: int):
    inv = inverses(N)
    print(f'N={N}')
    print('fix(G), simple circulant fix(G)')
    print('We now know that there exist some automorphism groups more complicated than Z_d and D_d for individual circulants.')
    print('   '+' '.join([f' {k} ' for k in range(1,N)]))
    for k_1 in range(1,N):
        fix_nums = [f'{k_1}:']
        for k_2 in range(1,N):
            if k_2 <= k_1:
                fix_nums.append(' - ')
            elif k_1 == 1 and N > 13 and k_2 == N//2:
                fix_nums.append('X')
            elif k_1 == 1 and N > 13 and k_2 == N - 1:
                fix_nums.append('X')
            else:
                G = createGraph([k_1,k_2], N)
                fix_num = fixing_number_set(G)[0]

                oK_1 = order(k_1,N)
                oK_2 = order(k_2,N)
                assert oK_1 is not None and oK_2 is not None

                circ_fix_num = None

                if divides(oK_1, oK_2):
                    circ_fix_num = (N-1) // oK_2
                elif divides(oK_2, oK_1):
                    circ_fix_num = (N-1) // oK_1

                if inv[k_1] == k_2:
                    circ_fix_num = 2 * (N-1) // oK_1

                fix_nums.append(f'{fix_num},{circ_fix_num if circ_fix_num is not None else 'N'}')

        print(' '.join(fix_nums))   

def make_animation():
    G = createGraph(7,10)

    fig, ax = plt.subplots()
    igraph = singlePlotAnim(G)

    rotating_time = 1 # s
    static_time = 0.5 #s
    swap_time = 1 # s

    total_time = rotating_time + static_time + swap_time + 1
    fps = 30
    num_frames = math.ceil(total_time * fps)
    num_rotating_frames = math.ceil(rotating_time * fps)
    num_static_frames = math.ceil(static_time * fps)
    num_swap_frames = math.ceil(swap_time * fps)

    rotating_cycle = [1,7,9,3]
    rotating_cycle_radius = 0.18
    rotating_cycle_pivot = np.array([0.75,0.5])

    swaps = [[2,1],[6,3],[8,9],[4,7], [0,5]]

    nodePos: dict[int, list[float]] = {
        0: [0.35, 0.2],
        1: [1-0.25,0.68],
        2: [0.07, 0.5],
        3: [1-0.07, 0.5],
        4: [0.25, 0.68],
        5: [1-0.35, 0.2],
        6: [0.25, 0.32],
        7: [1-0.43,0.5],
        8: [0.43, 0.5],
        9: [1-0.25,0.32]
    }

    nodePaths: dict[int, np.ndarray] = {
        node: np.tile(xy, (num_frames, 1)) for node, xy in nodePos.items()
    }

    node_angles = [2 * np.pi * i / len(rotating_cycle) for i in range(len(rotating_cycle))]
    thetas = np.linspace(np.pi/2, 0, num_rotating_frames)

    for i, node in enumerate(rotating_cycle):
        node_thetas = thetas + node_angles[i]

        nodePaths[node][:num_rotating_frames,0] = rotating_cycle_pivot[0] + rotating_cycle_radius * np.cos(node_thetas)
        nodePaths[node][:num_rotating_frames,1] = rotating_cycle_pivot[1] + rotating_cycle_radius * np.sin(node_thetas)
        nodePaths[node][num_rotating_frames:] = nodePaths[node][num_rotating_frames - 1]

    swap_start = num_rotating_frames + num_static_frames
    swap_end = swap_start + num_swap_frames

    for i, (nodea,nodeb) in enumerate(swaps):
        for fro, to in [(nodea, nodeb), (nodeb, nodea)]:
            node_x = np.linspace(nodePaths[fro][swap_start][0], nodePaths[to][swap_start][0], num_swap_frames)
            nodePaths[fro][swap_start: swap_end, 0] = node_x
            node_y = np.linspace(nodePaths[fro][swap_start][1], nodePaths[to][swap_start][1], num_swap_frames)
            nodePaths[fro][swap_start: swap_end, 1] = node_y

            nodePaths[fro][swap_end:] = nodePaths[fro][swap_end - 1]

    def update(ii):
        assert igraph.node_positions is not None
        for nodeid in igraph.nodes:
            igraph.node_positions[nodeid] = nodePaths[nodeid][ii, ...]

        igraph._update_node_artists(igraph.nodes)
        igraph._update_node_label_positions()
        edges = igraph._get_stale_edges(igraph.nodes)
        igraph._update_edges(edges)
        return []

    anim = FuncAnimation(fig, update, frames=num_frames, interval=1000/fps, blit=False)

    anim.save("./anims/a.gif", writer=PillowWriter(fps=20))

plt.show()