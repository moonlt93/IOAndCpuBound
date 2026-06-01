package com.demo.webfluxside.adapter

import com.demo.webfluxside.domain.entity.Attraction
import com.demo.webfluxside.port.MysqlAttractionPort
import com.demo.webfluxside.repository.MysqlAttractionRepository
import org.springframework.beans.factory.annotation.Qualifier
import org.springframework.jdbc.core.JdbcTemplate
import org.springframework.stereotype.Component
import java.time.LocalDateTime

@Component
class MysqlAdapter(
    private val attractionRepository: MysqlAttractionRepository,
    @Qualifier("mysqlJdbcTemplate")
    private val jdbcTemplate: JdbcTemplate,
) : MysqlAttractionPort {

    override fun getAttractions(startMonth: Int, endMonth: Int): List<Attraction> {
        // MySQL Adapter
        jdbcTemplate.execute("SELECT SLEEP(2)")
        return attractionRepository.findByCreatedAtBetween(
            LocalDateTime.of(2025, startMonth, 1, 0, 0),
            LocalDateTime.of(2025, endMonth, 1, 0, 0)
        )
    }

}