package com.demo.webfluxside.port

import java.time.LocalDateTime

interface PostgresqlAttractionPort {

    fun countByMonth (startMonth: Int, endDate: Int): Long

}
