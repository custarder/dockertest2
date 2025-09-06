from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST, require_http_methods
from users.models import User, UserAddress
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
<<<<<<< HEAD
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.urls import reverse
from .tokens import email_verification_token_generator
=======
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.urls import reverse
>>>>>>> 7c9ef76 (Initial commit)
from .forms import (
    UserForm,
    UserAddressForm,
    RegistrationForm,
    LoginForm,
    UserAddressFormSet,
)
from anymail.message import AnymailMessage
from django.core.exceptions import ValidationError
<<<<<<< HEAD
from django.http import HttpResponse
=======
>>>>>>> 7c9ef76 (Initial commit)


def send_verification_mail(request, user, email):
    try:
<<<<<<< HEAD
        # 製作 token - 使用自定義的 token 生成器
        token = email_verification_token_generator.make_token(user)
=======
        # 製作 token
        token = default_token_generator.make_token(user)
>>>>>>> 7c9ef76 (Initial commit)
        uid = urlsafe_base64_encode(force_bytes(user.pk))

        # 製作驗證連結
        verify_url = request.build_absolute_uri(
            reverse("users:verify_email", kwargs={"uid": uid, "token": token})
        )

        # 使用 anymail 發送模板郵件
        mail = AnymailMessage(
            template_id="註冊驗證信",
            to=[email],
        )

        # 設定模板變數
        mail.merge_global_data = {"verify_url": verify_url}

        mail.send()
        return True

    except Exception as e:
        print(f"寄送驗證信時發生錯誤: {e}")
        return False


def new(request):
    if request.user.is_authenticated:
        messages.info(request, "您已經登入了")
        return redirect("groups:index")
    form = RegistrationForm()
    return render(request, "users/new.html", {"form": form})


@require_POST
def create(request):
    new_user_form = RegistrationForm(request.POST)
    if not new_user_form.is_valid():
        return render(request, "users/new.html", {"form": new_user_form})

    try:
        new_user = new_user_form.save()

        # 寄信
        success = send_verification_mail(request, new_user, new_user.email)
<<<<<<< HEAD
        modal_content = (
            "驗證信已發送，請至您的信箱點擊驗證連結"
            if success
            else "驗證信發送失敗，請稍後至個人頁面再次驗證"
        )

        request.session["verify_email_modal"] = {
            "modalShow": True,
            "title": "註冊成功",
            "content": modal_content,
            "img": "assets/register.svg",
        }

        login(request, new_user)
        return redirect("pages:homepage")
=======
        if success:
            messages.success(
                request,
                "驗證信已發送，請至您的信箱點擊驗證連結",
                extra_tags="verify register",
            )
        else:
            messages.warning(
                request,
                "但驗證信發送失敗，請稍後至個人頁面驗證",
                extra_tags="verify register",
            )

        login(request, new_user)
        return redirect("groups:index")
>>>>>>> 7c9ef76 (Initial commit)

    except Exception as e:
        print(f"註冊時發生錯誤: {e}")
        messages.error(request, "註冊失敗，請稍後再試")
        return render(request, "users/new.html", {"form": new_user_form})


def sessions_new(request):
    if request.user.is_authenticated:
        messages.info(request, "您已經登入了")
        return redirect("groups:index")
    if request.GET.get("next"):
        messages.warning(request, "請先登入，以繼續訪問頁面")

    form = LoginForm()
    return render(request, "users/sessions_new.html", {"form": form})


@require_POST
def sessions_create(request):
    form = LoginForm(request.POST)
    if not form.is_valid():
        return render(request, "users/sessions_new.html", {"form": form})

    email = form.cleaned_data.get("email")
    password = form.cleaned_data.get("password")
    remember_me = "remember_me" in request.POST

    user = authenticate(request, username=email, password=password)
    if user:
        login(request, user)

        if remember_me:
            request.session.set_expiry(60 * 60 * 24 * 10)

        next_url = request.POST.get("next")
        if next_url and next_url.strip():
            messages.success(request, "登入成功")
            return redirect(next_url)
        messages.success(request, "登入成功")
        return redirect("groups:index")

    else:
        messages.error(request, "帳號或密碼錯誤")
        return render(request, "users/sessions_new.html", {"form": form})


def sessions_delete(request):
    next_url = request.GET.get("next")
    if next_url and next_url.strip():
        logout(request)
        messages.success(request, "登出成功")
        return redirect(next_url)
    logout(request)
    messages.success(request, "登出成功")
    return redirect("groups:index")


<<<<<<< HEAD
@require_POST
=======
>>>>>>> 7c9ef76 (Initial commit)
@login_required
def check_email(request):
    # TODO: 個人頁面需要二次驗證
    user = request.user

    if user.is_verified:
        messages.info(request, "您的信箱已經驗證過了")
        return redirect("users:profiles")

    success = send_verification_mail(request, user, user.email)
<<<<<<< HEAD

    modal_title = (
        "已寄送驗證信，請至您的信箱點擊驗證連結"
        if success
        else "寄送驗證信失敗，請稍後嘗試"
    )
    modal_img = "assets/send_success.svg" if success else "assets/fail.svg"

    request.session["verify_email_modal"] = {
        "modalShow": True,
        "title": modal_title,
        "img": modal_img,
    }
=======
    if success:
        messages.success(
            request,
            "請至您的信箱點擊驗證連結",
            extra_tags="verify profile",
        )
    else:
        messages.warning(
            request,
            "請稍後再試",
            extra_tags="verify profile",
        )
>>>>>>> 7c9ef76 (Initial commit)

    return redirect("users:profiles")


def verify_email(request, uid, token):
    try:
        # 取得用戶
        user_id = force_str(urlsafe_base64_decode(uid))
        user = User.objects.get(pk=user_id)

        # 檢查 token 是否有效
<<<<<<< HEAD
        if email_verification_token_generator.check_token(user, token):
=======
        if default_token_generator.check_token(user, token):
>>>>>>> 7c9ef76 (Initial commit)
            user.is_verified = True
            user.save()
            login(request, user)
            messages.success(request, "驗證信箱成功！")
            return redirect("groups:index")
        else:
            # token 無效（可能過期）
            messages.error(
                request, "驗證連結已過期。如果您已註冊，請登入後重新發送驗證信"
            )
            return redirect("users:sessions_new")

    # 處理 user 不存在、連結錯誤
    except (User.DoesNotExist, ValueError, TypeError):
        messages.error(request, "無效的驗證連結。如果您尚未註冊，請先註冊帳號")
        return redirect("users:new")

    except Exception:
        messages.error(request, "驗證發生錯誤，如果您已註冊，請登入後重新發送驗證信")
        return redirect("users:new")


# 查看個人頁面
@login_required
def profiles(request):
    user = request.user
    user_form = UserForm(instance=user)
    user_addresses = UserAddress.objects.filter(user=user).order_by(
        "-is_default", "-created_at"
    )

    user_address_forms = UserAddressFormSet(queryset=user_addresses)

<<<<<<< HEAD
    # 取出寄信 modal 狀態
    verify_email_modal = request.session.pop("verify_email_modal", None)
    context = {
        "user_form": user_form,
        "user_address_forms": user_address_forms,
        "verify_email_modal": verify_email_modal,
    }
    return render(
        request,
        "users/profiles_section.html",
        context,
=======
    return render(
        request,
        "users/profiles_section.html",
        {"user_form": user_form, "user_address_forms": user_address_forms},
>>>>>>> 7c9ef76 (Initial commit)
    )


# 編輯或更新個人資訊
@login_required
def profiles_edit(request):
    user = request.user

    # POST 請求，更新資訊
    if request.method == "POST":
        user_form = UserForm(request.POST, request.FILES, instance=user)
        if user_form.is_valid():
            user_form.save()
            updated_form = UserForm(instance=user)

            # 儲存成功，返回顯示模式
<<<<<<< HEAD
            messages.success(request, "用戶資訊更新成功")
            context = {
                "user_form": updated_form,
                "partial_msg_show": True,
=======
            context = {
                "user_form": updated_form,
                "message": "用戶資訊更新成功！",
                "type": "success",
                "show": True,
>>>>>>> 7c9ef76 (Initial commit)
            }
            return render(
                request,
                "users/shared/profiles.html",
                context,
            )

        else:
            # 有錯誤，返回編輯模式並顯示錯誤
<<<<<<< HEAD

            return render(
                request,
                "users/shared/profiles_edit.html",
                {"user_form": user_form},
=======
            context = {
                "user_form": user_form,
                "message": "更新發生錯誤，請稍後再試",
                "type": "error",
                "show": True,
            }
            return render(
                request,
                "users/shared/profiles.html",
                context,
>>>>>>> 7c9ef76 (Initial commit)
            )

    # GET 請求，顯示編輯表單
    else:
        user_form = UserForm(instance=user)
        return render(
            request,
            "users/shared/profiles_edit.html",
            {"user_form": user_form},
        )


# 顯示編輯畫面或更新地址
@login_required
def address_edit(request, address_id):
    user = request.user
    address = get_object_or_404(UserAddress, pk=address_id, user=user)

    # POST 請求，更新地址
    if request.method == "POST":
        # 得到原本的預設狀態
        original_is_default = address.is_default

        # 處理表單
        user_address_form = UserAddressForm(request.POST, instance=address)
        if user_address_form.is_valid():
            try:
                # 保存地址
                user_address_form.save()

                # 檢查是否變成了預設地址
                if not original_is_default and address.is_default:
                    # 重新抓所有地址
                    user_addresses = UserAddress.objects.filter(user=user).order_by(
                        "-is_default", "-created_at"
                    )
                    all_address_forms = UserAddressFormSet(queryset=user_addresses)

<<<<<<< HEAD
                    # 使用 Django 內置消息系統
                    messages.success(request, "地址更新成功！")

=======
>>>>>>> 7c9ef76 (Initial commit)
                    # render 包含 OOB
                    return render(
                        request,
                        "users/shared/address_with_oob.html",
                        {
<<<<<<< HEAD
                            "all_address_forms": all_address_forms,
                            "include_address_list_oob": True,
                            "partial_msg_show": True,
=======
                            # "user_address_form": user_address_form,
                            "all_address_forms": all_address_forms,
                            "include_address_list_oob": True,
                            "message": "地址更新成功！",
                            "type": "success",
                            "show": True,
>>>>>>> 7c9ef76 (Initial commit)
                        },
                    )

                # 預設沒動，只回更新的地址
                # 不包含 OOB 更新
<<<<<<< HEAD
                messages.success(request, "地址更新成功")

                context = {
                    "user_address_form": user_address_form,
                    "partial_msg_show": True,
=======
                context = {
                    "user_address_form": user_address_form,
                    "message": "地址更新成功！",
                    "type": "success",
                    "show": True,
                    "include_address_list_oob": False,
>>>>>>> 7c9ef76 (Initial commit)
                }
                return render(
                    request,
                    "users/shared/address.html",
                    context,
                )

            except ValidationError as e:
<<<<<<< HEAD
                messages.error(request, "; ".join(e.messages))

                context = {
                    "user_address_form": user_address_form,
                    "return_edit": True,
                    "partial_msg_show": True,
=======
                context = {
                    "user_address_form": user_address_form,
                    "message": "; ".join(e.messages),
                    "type": "error",
                    "show": True,
>>>>>>> 7c9ef76 (Initial commit)
                }
                return render(
                    request,
                    "users/shared/address_edit.html",
                    context,
                )

        else:
            # 有錯誤，回到編輯模式並顯示錯誤
            context = {
                "user_address_form": user_address_form,
<<<<<<< HEAD
                "return_edit": True,
            }
            return render(request, "users/shared/address_edit.html", context)
=======
                # "message": "更新發生錯誤，請稍後再試",
                # "type": "error",
                # "show": True,
            }
            return render(
                request,
                "users/shared/address_edit.html",
                {"user_address_form": user_address_form},
            )
>>>>>>> 7c9ef76 (Initial commit)

    # GET 請求，顯示編輯頁面
    else:
        user_address_form = UserAddressForm(instance=address)
        return render(
            request,
            "users/shared/address_edit.html",
<<<<<<< HEAD
            {"user_address_form": user_address_form, "first_edit": True},
=======
            {"user_address_form": user_address_form},
>>>>>>> 7c9ef76 (Initial commit)
        )


# 刪除地址
@require_http_methods(["DELETE"])
@login_required
def address_delete(request, address_id):
    user = request.user
    target_address = get_object_or_404(UserAddress, pk=address_id, user=user)

    try:
        target_address.delete()
<<<<<<< HEAD
        messages.success(request, "地址刪除成功！")

=======
>>>>>>> 7c9ef76 (Initial commit)
        user_address_form = UserAddressForm(instance=target_address)
        context = {
            "user_address_form": user_address_form,
            "delete": True,
<<<<<<< HEAD
            "partial_msg_show": True,
=======
            "message": "地址刪除成功！",
            "type": "success",
            "show": True,
>>>>>>> 7c9ef76 (Initial commit)
        }
        return render(request, "users/shared/address.html", context)

    except ValidationError as e:
<<<<<<< HEAD
        messages.error(request, "; ".join(e.messages))

        user_address_form = UserAddressForm(instance=target_address)
        context = {
            "user_address_form": user_address_form,
            "partial_msg_show": True,
=======
        user_address_form = UserAddressForm(instance=target_address)
        context = {
            "user_address_form": user_address_form,
            "message": "; ".join(e.messages),
            "type": "error",
            "show": True,
>>>>>>> 7c9ef76 (Initial commit)
        }
        return render(request, "users/shared/address.html", context)


# 新增地址
@login_required
def address_create(request):
    user = request.user

<<<<<<< HEAD
    # 從 GET 或 POST 讀 order_id
    # GET 表示從選擇地址頁面要求新增地址空表單
    # POST 表示從選擇地址頁面要求新增地址並導向訂單確認頁
    order_id = (
        request.GET.get("order_id")
        if request.method == "GET"
        else request.POST.get("order_id")
    )

    # POST 請求，新增地址
    if request.method == "POST":
        address_form = UserAddressForm(request.POST)

=======
    # POST 請求，新增地址
    if request.method == "POST":
        address_form = UserAddressForm(request.POST)
>>>>>>> 7c9ef76 (Initial commit)
        if address_form.is_valid():
            # 創建新地址
            new_address_form = address_form.save(commit=False)
            new_address_form.user = user
            new_address_form.save()
<<<<<<< HEAD

            # 代表是從選擇地址來的
            if order_id:

                # 轉址把 order 和 address 帶過去
                url = f"{reverse('orders:check_order', args=[order_id])}?address_id={new_address_form.id}"

                # 回覆帶 HX-Redirect
                response = HttpResponse("")
                response["HX-Redirect"] = url
                return response

            else:
                # 重新載入地址列表供 OOB 使用
                user_addresses = UserAddress.objects.filter(user=user).order_by(
                    "-is_default", "-created_at"
                )
                user_address_forms = UserAddressFormSet(queryset=user_addresses)

                messages.success(request, "地址新增成功！")

                context = {
                    "user_address_forms": user_address_forms,
                    "partial_msg_show": True,
                    "include_address_list_oob": True,
                }
                # 成功時關閉彈窗並使用 OOB 更新地址列表
                return render(
                    request,
                    "users/shared/address_create_success.html",
                    context,
                )
        else:
            # 表單驗證失敗時，需要回傳帶有錯誤訊息的彈窗
            return render(
                request,
                "users/shared/address_create.html",
                {
                    "user_address_form": address_form,
                },
=======
            messages.success(request, "新增地址成功")

            # 重新載入地址列表供 OOB 使用
            user_addresses = UserAddress.objects.filter(user=user).order_by(
                "-is_default", "-created_at"
            )
            user_address_forms = UserAddressFormSet(queryset=user_addresses)

            context = {
                "user_address_forms": user_address_forms,
                "message": "地址新增成功！",
                "type": "success",
                "show": True,
                "include_address_list_oob": True,
            }
            return render(
                request,
                "users/shared/address_create_success.html",
                context,
            )
        else:
            return render(
                request,
                "users/shared/address_create.html",
                {"user_address_form": address_form},
>>>>>>> 7c9ef76 (Initial commit)
            )

    # GET 請求，取得地址空表單
    else:
        blank_address_form = UserAddressForm()
        return render(
            request,
            "users/shared/address_create.html",
<<<<<<< HEAD
            {
                "user_address_form": blank_address_form,
                "order_id": order_id,
            },
=======
            {"user_address_form": blank_address_form},
>>>>>>> 7c9ef76 (Initial commit)
        )


# 取消更新、取消新增
@login_required
def address_cancel(request, address_id):
    user = request.user

    # 代表是取消新增
    if address_id == 0:
<<<<<<< HEAD
        return HttpResponse("")
=======
        return render(request, "users/shared/create_btn.html")
>>>>>>> 7c9ef76 (Initial commit)
    address = get_object_or_404(UserAddress, pk=address_id, user=user)
    user_address_form = UserAddressForm(instance=address)

    return render(
        request, "users/shared/address.html", {"user_address_form": user_address_form}
    )
