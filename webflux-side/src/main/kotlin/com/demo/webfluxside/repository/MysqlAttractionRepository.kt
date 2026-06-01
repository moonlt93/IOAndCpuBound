package com.demo.webfluxside.repository

import com.demo.webfluxside.domain.entity.Attraction
import org.springframework.data.jpa.repository.JpaRepository
import org.springframework.data.jpa.repository.Query
import java.time.LocalDateTime

interface MysqlAttractionRepository : JpaRepository<Attraction, Long> {

    @Query("""
    SELECT a
    FROM Attraction a
    WHERE a.createdAt >= :startDate
      AND a.createdAt < :endDate
""")
    fun findByCreatedAtBetween(
        startDate: LocalDateTime,
        endDate: LocalDateTime
    ): List<Attraction>

}
