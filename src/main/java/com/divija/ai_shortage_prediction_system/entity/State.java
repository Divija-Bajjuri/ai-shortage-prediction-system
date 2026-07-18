package com.divija.ai_shortage_prediction_system.entity;

import jakarta.persistence.*;

@Entity
@Table(name = "states")
public class State {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(name = "state_name", nullable = false, unique = true)
    private String stateName;

    @Column(name = "state_code", nullable = false, unique = true, length = 5)
    private String stateCode;

    public State() {
    }

    public State(Long id, String stateName, String stateCode) {
        this.id = id;
        this.stateName = stateName;
        this.stateCode = stateCode;
    }

    public Long getId() {
        return id;
    }

    public String getStateName() {
        return stateName;
    }

    public void setStateName(String stateName) {
        this.stateName = stateName;
    }

    public String getStateCode() {
        return stateCode;
    }

    public void setStateCode(String stateCode) {
        this.stateCode = stateCode;
    }
}