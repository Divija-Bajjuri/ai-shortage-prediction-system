package com.divija.ai_shortage_prediction_system.entity;

import jakarta.persistence.*;
import java.time.LocalDate;

@Entity
@Table(name = "news_articles")
public class NewsArticle {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    private String title;

    @Column(length = 5000)
    private String description;

    private String source;

    private String category;

    private String affectedState;

    private String affectedDistrict;

    private LocalDate publishedDate;

    private String newsUrl;

    public NewsArticle() {
    }

    public Long getId() {
        return id;
    }

    public String getTitle() {
        return title;
    }

    public void setTitle(String title) {
        this.title = title;
    }

    public String getDescription() {
        return description;
    }

    public void setDescription(String description) {
        this.description = description;
    }

    public String getSource() {
        return source;
    }

    public void setSource(String source) {
        this.source = source;
    }

    public String getCategory() {
        return category;
    }

    public void setCategory(String category) {
        this.category = category;
    }

    public String getAffectedState() {
        return affectedState;
    }

    public void setAffectedState(String affectedState) {
        this.affectedState = affectedState;
    }

    public String getAffectedDistrict() {
        return affectedDistrict;
    }

    public void setAffectedDistrict(String affectedDistrict) {
        this.affectedDistrict = affectedDistrict;
    }

    public LocalDate getPublishedDate() {
        return publishedDate;
    }

    public void setPublishedDate(LocalDate publishedDate) {
        this.publishedDate = publishedDate;
    }

    public String getNewsUrl() {
        return newsUrl;
    }

    public void setNewsUrl(String newsUrl) {
        this.newsUrl = newsUrl;
    }
}