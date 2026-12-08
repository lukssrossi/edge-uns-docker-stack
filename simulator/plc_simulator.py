"""Simulated Modbus TCP industrial press & furnace telemetry server."""

import asyncio
import logging
import random

from pymodbus.datastore import (
    ModbusSequentialDataBlock,
    ModbusServerContext,
    ModbusSlaveContext,
)
from pymodbus.server import StartAsyncTcpServer

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger("plc-simulator")


async def update_telemetry(context: ModbusServerContext) -> None:
    """Update holding registers every 2 seconds with realistic press telemetry."""
    slave_id = 0x00
    cycle_count = 1000
    temp_x10 = 4120  # 412.0 C

    while True:
        fault_code = 0 if random.random() > 0.04 else 104
        state = 2 if fault_code else 1  # 1 = RUNNING, 2 = FAULT

        if state == 1:
            cycle_count = (cycle_count + random.randint(1, 3)) % 65535
            rate_x10 = random.randint(175, 205)  # 17.5 - 20.5 pcs/min
        else:
            rate_x10 = 0

        temp_x10 = max(3900, min(4350, temp_x10 + random.randint(-8, 8)))

        # HR0: cycle_count, HR1: rate_x10, HR2: furnace_temp_x10, HR3: state, HR4: fault_code
        context[slave_id].setValues(
            3, 0, [cycle_count, rate_x10, temp_x10, state, fault_code]
        )
        logger.debug(
            "Registers updated: cycles=%d rate=%.1f temp=%.1f state=%d fault=%d",
            cycle_count,
            rate_x10 / 10.0,
            temp_x10 / 10.0,
            state,
            fault_code,
        )
        await asyncio.sleep(2.0)


async def main() -> None:
    store = ModbusSlaveContext(
        hr=ModbusSequentialDataBlock(0, [1000, 185, 4120, 1, 0] + [0] * 15)
    )
    context = ModbusServerContext(slaves=store, single=True)
    asyncio.create_task(update_telemetry(context))
    logger.info("Starting Modbus TCP PLC Simulator on 0.0.0.0:5020")
    await StartAsyncTcpServer(context=context, address=("0.0.0.0", 5020))


if __name__ == "__main__":
    asyncio.run(main())
