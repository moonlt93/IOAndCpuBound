package com.demo.webfluxside.adapter

import com.demo.webfluxside.port.PostgresqlAttractionPort
import org.springframework.beans.factory.annotation.Qualifier
import org.springframework.jdbc.core.JdbcTemplate
import org.springframework.stereotype.Component
import java.sql.Timestamp
import java.time.LocalDateTime

@Component
class PostgresqlAdapter(
    @Qualifier("postgresqlJdbcTemplate")
    private val jdbcTemplate: JdbcTemplate
) : PostgresqlAttractionPort {

    override fun countByMonth (

        startMonth: Int,
        endDate: Int

    ): Long {

        jdbcTemplate.execute("SELECT pg_sleep(2)")

        return jdbcTemplate.queryForObject(

            """
            SELECT COUNT(*)
            FROM attractions
            WHERE created_at >= ?
              AND created_at < ?
            """.trimIndent(),
            Long::class.java,
            Timestamp.valueOf(LocalDateTime.of(2025, startMonth, 1, 0, 0)),
            Timestamp.valueOf(LocalDateTime.of(2025, endDate, 1, 0, 0))

        ) ?: 0L

    }

}