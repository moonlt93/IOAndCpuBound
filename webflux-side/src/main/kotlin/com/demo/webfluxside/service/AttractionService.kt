package com.demo.webfluxside.service

import com.demo.webfluxside.domain.event.StreamEvent
import com.demo.webfluxside.port.MysqlAttractionPort
import com.demo.webfluxside.port.PostgresqlAttractionPort
import com.demo.webfluxside.port.RedisAttractionPort
import com.demo.webfluxside.usecase.DBUseCase
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.async
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.channelFlow
import org.springframework.stereotype.Service

@Service
class AttractionService(
    private val mysqlAttractionPort: MysqlAttractionPort,
    private val redisAttractionPort: RedisAttractionPort,
    private val postgresqlAttractionPort: PostgresqlAttractionPort
) : DBUseCase {

    override fun syncCalculateIO(startMonth: Int, endMonth: Int): Int {
        val attractions = mysqlAttractionPort.getAttractions(startMonth, endMonth)
        val counter = attractions.count { it.decreaseCounter() }
        val value = redisAttractionPort.getUser(1L)
        val count = postgresqlAttractionPort.countByMonth(startMonth, endMonth)

        return counter + count.toInt() + 1;
    }

    override fun streamCalculateIO(

        startMonth: Int,
        endMonth: Int

    ): Flow<StreamEvent> = channelFlow {

        send(StreamEvent("START", "비동기 I/O 계산 시작"))
        val mysqlDeferred = async(Dispatchers.IO) {

            val attractions = mysqlAttractionPort.getAttractions(startMonth, endMonth)
            val counter = attractions.count { it.decreaseCounter() }
            send(StreamEvent("MYSQL_DONE", "MySQL 조회 및 counter 감소 완료", counter))

            counter

        }

        val redisDeferred = async(Dispatchers.IO) {
            val value = redisAttractionPort.getUser(1L)
            send(StreamEvent("REDIS_DONE", "Redis 조회 완료", value))
            value
        }

        val postgresDeferred = async(Dispatchers.IO) {

            val count = postgresqlAttractionPort.countByMonth(startMonth, endMonth)
            send(StreamEvent("POSTGRES_DONE", "PostgreSQL 조회 완료", count))
            count

        }

        val mysqlCounter = mysqlDeferred.await()
        val redisValue = redisDeferred.await()
        val postgresCount = postgresDeferred.await()
        val total = mysqlCounter + postgresCount.toInt() + if (redisValue.isNotBlank()) 1 else 0
        send(StreamEvent("DONE", "전체 계산 완료", total))

    }

    override suspend fun asyncCalculateIO(

        startMonth: Int,
        endMonth: Int

    ): Int = coroutineScope {

        val mysqlDeferred = async(Dispatchers.IO) {

            val attractions = mysqlAttractionPort.getAttractions(startMonth, endMonth)

            attractions.count { it.decreaseCounter() }

        }

        val redisDeferred = async(Dispatchers.IO) {

            redisAttractionPort.getUser(1L)

        }

        val postgresDeferred = async(Dispatchers.IO) {

            postgresqlAttractionPort.countByMonth(startMonth, endMonth)

        }

        val mysqlCounter = mysqlDeferred.await()
        val redisValue = redisDeferred.await()
        val postgresCount = postgresDeferred.await()

        mysqlCounter + postgresCount.toInt() + if (redisValue.isNotBlank()) 1 else 0

    }

}
