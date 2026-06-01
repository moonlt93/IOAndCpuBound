package com.demo.webfluxside.domain.entity

import jakarta.persistence.Column
import jakarta.persistence.Entity
import jakarta.persistence.GeneratedValue
import jakarta.persistence.GenerationType
import jakarta.persistence.Id
import jakarta.persistence.Index
import jakarta.persistence.Table
import java.time.LocalDateTime

@Entity
@Table(
    name = "attractions",
    indexes = [
        Index(
            name = "idx_attractions_created_at",
            columnList = "created_at"
        )
    ]
)

class Attraction(

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    val id: Long = 0L,

    @Column(nullable = false, length = 255)
    val title: String,

    @Column(nullable = false)
    val latitude: Double,

    @Column(nullable = false)
    val longitude: Double,

    @Column(nullable = false, length = 50)
    val category: String,

    @Column(nullable = false)
    val score: Long,

    @Column(nullable = false)
    var counter: Int = 100,

    @Column(name = "created_at", nullable = false)
    val createdAt: LocalDateTime

) {

    fun decreaseCounter(): Boolean {
        if (this.counter <= 0) throw IllegalStateException()
        this.counter -= 1

        return true
    }

}