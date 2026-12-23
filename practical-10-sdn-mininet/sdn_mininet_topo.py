from mininet.cli import CLI
from mininet.link import TCLink
from mininet.log import setLogLevel
from mininet.net import Mininet
from mininet.node import OVSKernelSwitch, RemoteController
from mininet.topo import Topo


class StudentSDNTopo(Topo):
    def build(self):
        s1 = self.addSwitch("s1", protocols="OpenFlow13")
        s2 = self.addSwitch("s2", protocols="OpenFlow13")
        s3 = self.addSwitch("s3", protocols="OpenFlow13")

        h1 = self.addHost("h1", ip="10.0.0.1/24", mac="00:00:00:00:00:01")
        h2 = self.addHost("h2", ip="10.0.0.2/24", mac="00:00:00:00:00:02")
        h3 = self.addHost("h3", ip="10.0.0.3/24", mac="00:00:00:00:00:03")
        h4 = self.addHost("h4", ip="10.0.0.4/24", mac="00:00:00:00:00:04")

        self.addLink(s1, s2, bw=100, delay="2ms")
        self.addLink(s1, s3, bw=100, delay="2ms")
        self.addLink(s2, h1, bw=50, delay="1ms")
        self.addLink(s2, h2, bw=50, delay="1ms")
        self.addLink(s3, h3, bw=50, delay="1ms")
        self.addLink(s3, h4, bw=50, delay="1ms")


def run():
    setLogLevel("info")
    topo = StudentSDNTopo()
    net = Mininet(
        topo=topo,
        switch=OVSKernelSwitch,
        controller=lambda name: RemoteController(name, ip="127.0.0.1", port=6653),
        link=TCLink,
        autoSetMacs=True,
    )
    net.start()
    net.pingAll()
    CLI(net)
    net.stop()


if __name__ == "__main__":
    run()
