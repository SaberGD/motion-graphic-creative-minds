"""Distance-sampled tram route and continuous vehicle timing."""

from bisect import bisect_right
import math


def unit(a, b, t):
    return max(0.0, min(1.0, (t - a) / (b - a)))


def ease(u):
    return u * u * (3 - 2 * u)


def road_height(y):
    return 5.75 * ease(unit(11.0, 35.0, -y))


# Depot apron, stopped gate, curved tram junction, tunnel and flat relay pad.
PLAN = ((.85, 28), (.85, 21), (.85, 14), (.85, 8), (.85, 6.10), (.94, 4.65),
        (2.15, 2.92), (4.88, 1.21), (6.72, -.65), (7.23, -3.52), (7.23, -7.4),
        (7.23, -12.0), (7.23, -18.0), (7.23, -25.0), (7.23, -32.0), (7.23, -37.5),
        (7.23, -44.0), (7.23, -53.0))
AXLE = 1.27
TIRE_RADIUS = .382
TRACK = .925


def _spline(p, a, b, q, u):
    # The derivative stays continuous at knots. Weighted tangents keep the tight junction smooth.
    da, db, dc = math.dist(p, a), math.dist(a, b), math.dist(b, q)
    u2, u3 = u*u, u*u*u
    return tuple((2*u3-3*u2+1)*a[i] + (u3-2*u2+u)*(b[i]-p[i])*db/(da+db)
                 + (-2*u3+3*u2)*b[i] + (u3-u2)*(q[i]-a[i])*db/(db+dc) for i in range(2))


class Route:
    def __init__(self):
        self.points = []
        self.lengths = []
        for i, (a, b) in enumerate(zip(PLAN, PLAN[1:])):
            previous = PLAN[max(i-1, 0)]
            following = PLAN[min(i+2, len(PLAN)-1)]
            for step in range(30):
                x, y = _spline(previous, a, b, following, step / 30)
                self.points.append((x, y, road_height(y)))
        self.points.append((*PLAN[-1], road_height(PLAN[-1][1])))
        cumulative = 0.0
        for i, point in enumerate(self.points):
            if i:
                cumulative += math.dist(point, self.points[i-1])
            self.lengths.append(cumulative)

    def sample(self, length):
        length = max(0.0, min(length, self.lengths[-1]))
        i = max(0, min(bisect_right(self.lengths, length)-1, len(self.lengths)-2))
        u = (length-self.lengths[i]) / (self.lengths[i+1]-self.lengths[i])
        return tuple(a+(b-a)*u for a,b in zip(self.points[i],self.points[i+1]))

    def at_y(self, y):
        j = min(range(len(self.points)), key=lambda k: abs(self.points[k][1]-y))
        return self.lengths[j]


def travel_curve(route, arrival):
    """A spatially continuous path with analytically stationary gate and arrival holds."""
    # Entries are elapsed second and distance sampled at a set landmark.
    knots = [(0.0, route.at_y(18.90)), (4.02, route.at_y(18.90)), (4.55, route.at_y(18.31)),
             (5.45, route.at_y(15.85)), (6.25, route.at_y(9.9)), (6.90, route.at_y(6.12)),
             (10.20, route.at_y(6.12)), (11.02, route.at_y(4.8)), (12.14, route.at_y(1.35)),
             (13.98, route.at_y(-7.8)), (15.35, route.at_y(-14.25)), (17.25, route.at_y(-22.7)),
             (19.14, route.at_y(-30.6)), (20.4, route.at_y(-35.6)), (arrival, route.at_y(-40.35)),
             (30.0, route.at_y(-40.35))]
    slopes = [(b[1]-a[1])/(b[0]-a[0]) for a,b in zip(knots,knots[1:])]
    tangents = [slopes[0]]
    for left,right in zip(slopes,slopes[1:]):
        tangents.append(2*left*right/(left+right) if left*right>0 else 0.0)
    tangents.append(slopes[-1])

    def distance(t):
        i = max(0,min(bisect_right([k[0] for k in knots],t)-1,len(knots)-2))
        (a,x),(b,y) = knots[i:i+2]
        u = unit(a,b,t)
        return ((2*u**3-3*u*u+1)*x + (u**3-2*u*u+u)*tangents[i]*(b-a)
                + (-2*u**3+3*u*u)*y + (u**3-u*u)*tangents[i+1]*(b-a))

    return distance
