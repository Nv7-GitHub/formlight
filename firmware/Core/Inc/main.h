/* USER CODE BEGIN Header */
/**
  ******************************************************************************
  * @file           : main.h
  * @brief          : Header for main.c file.
  *                   This file contains the common defines of the application.
  ******************************************************************************
  * @attention
  *
  * Copyright (c) 2026 STMicroelectronics.
  * All rights reserved.
  *
  * This software is licensed under terms that can be found in the LICENSE file
  * in the root directory of this software component.
  * If no LICENSE file comes with this software, it is provided AS-IS.
  *
  ******************************************************************************
  */
/* USER CODE END Header */

/* Define to prevent recursive inclusion -------------------------------------*/
#ifndef __MAIN_H
#define __MAIN_H

#ifdef __cplusplus
extern "C" {
#endif

/* Includes ------------------------------------------------------------------*/
#include "stm32g4xx_hal.h"

/* Private includes ----------------------------------------------------------*/
/* USER CODE BEGIN Includes */

/* USER CODE END Includes */

/* Exported types ------------------------------------------------------------*/
/* USER CODE BEGIN ET */

/* USER CODE END ET */

/* Exported constants --------------------------------------------------------*/
/* USER CODE BEGIN EC */

/* USER CODE END EC */

/* Exported macro ------------------------------------------------------------*/
/* USER CODE BEGIN EM */

/* USER CODE END EM */

/* Exported functions prototypes ---------------------------------------------*/
void Error_Handler(void);

/* USER CODE BEGIN EFP */

/* USER CODE END EFP */

/* Private defines -----------------------------------------------------------*/
#define PWM_PERIOD 27200
#define PWM_MIN_COMPARE 272
#define DEADTIME_TICKS 27
#define NTC_LED1_Pin GPIO_PIN_0
#define NTC_LED1_GPIO_Port GPIOC
#define NTC_LED2_Pin GPIO_PIN_1
#define NTC_LED2_GPIO_Port GPIOC
#define NTC_DRV_Pin GPIO_PIN_2
#define NTC_DRV_GPIO_Port GPIOC
#define ISNS2_Pin GPIO_PIN_0
#define ISNS2_GPIO_Port GPIOA
#define ISNS1_Pin GPIO_PIN_1
#define ISNS1_GPIO_Port GPIOA
#define VBAT_SNS_Pin GPIO_PIN_2
#define VBAT_SNS_GPIO_Port GPIOA
#define VOUT1_SNS_Pin GPIO_PIN_3
#define VOUT1_SNS_GPIO_Port GPIOA
#define VOUT2_SNS_Pin GPIO_PIN_6
#define VOUT2_SNS_GPIO_Port GPIOA
#define PWM2_HI_Pin GPIO_PIN_6
#define PWM2_HI_GPIO_Port GPIOC
#define PWM2_LI_Pin GPIO_PIN_7
#define PWM2_LI_GPIO_Port GPIOC
#define PWM1_HI_Pin GPIO_PIN_8
#define PWM1_HI_GPIO_Port GPIOC
#define PWM1_LI_Pin GPIO_PIN_9
#define PWM1_LI_GPIO_Port GPIOC
#define ENC_A_Pin GPIO_PIN_8
#define ENC_A_GPIO_Port GPIOA
#define ENC_B_Pin GPIO_PIN_9
#define ENC_B_GPIO_Port GPIOA
#define ENC_PUSH_Pin GPIO_PIN_10
#define ENC_PUSH_GPIO_Port GPIOA
#define BTN_CONFIRM_Pin GPIO_PIN_11
#define BTN_CONFIRM_GPIO_Port GPIOA
#define BTN_BACK_Pin GPIO_PIN_12
#define BTN_BACK_GPIO_Port GPIOA
#define OLED_SCL_Pin GPIO_PIN_15
#define OLED_SCL_GPIO_Port GPIOA
#define DBG_TX_Pin GPIO_PIN_10
#define DBG_TX_GPIO_Port GPIOC
#define DBG_RX_Pin GPIO_PIN_11
#define DBG_RX_GPIO_Port GPIOC
#define OLED_SDA_Pin GPIO_PIN_7
#define OLED_SDA_GPIO_Port GPIOB

/* USER CODE BEGIN Private defines */

/* USER CODE END Private defines */

#ifdef __cplusplus
}
#endif

#endif /* __MAIN_H */
