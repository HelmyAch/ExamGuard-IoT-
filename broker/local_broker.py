"""
Broker MQTT local en Python pur (amqtt), utilisé quand Docker n'est pas
disponible. Écoute sur 0.0.0.0:1883, connexions anonymes autorisées
(réseau local uniquement, pour la démo).
"""

import asyncio
import logging

from amqtt.broker import Broker

CONFIG = {
    "listeners": {
        "default": {"type": "tcp", "bind": "0.0.0.0:1883"},
    },
    "plugins": {
        "amqtt.plugins.authentication.AnonymousAuthPlugin": {"allow_anonymous": True},
    },
}


async def main():
    broker = Broker(CONFIG)
    await broker.start()
    print("Broker MQTT ExamGuard actif sur le port 1883 (Ctrl+C pour arrêter)")
    await asyncio.Event().wait()


if __name__ == "__main__":
    logging.basicConfig(level=logging.WARNING)
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Broker arrêté.")
